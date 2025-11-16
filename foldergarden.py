import os
import json
import requests
import urllib.parse
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, Future
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from tqdm import tqdm

# --- Configuration ---
AUTH_COOKIE = "YOUR_AUTH_COOKIE_HERE"
USER_ID = "YOUR_USER_ID_HERE"
API_URL = f"https://api.filegarden.com/users/{USER_ID}/pipe"
MAX_WORKERS = 50  # Increase for better network. 50 is a good starting point for high speed.

# --- Global Session with Retries and Larger Pool ---
session = requests.Session()
retry_strategy = Retry(total=5, backoff_factor=0.3, status_forcelist=[500, 502, 503, 504])
adapter = HTTPAdapter(pool_connections=MAX_WORKERS, pool_maxsize=MAX_WORKERS, max_retries=retry_strategy)
session.mount("https://", adapter)
session.mount("http://", adapter)

# --- Shared Headers ---
BASE_HEADERS = {
    "accept": "*/*", "cache-control": "no-cache", "origin": "https://filegarden.com",
    "referer": "https://filegarden.com/", "user-agent": "Mozilla/5.0",
    "Cookie": f"auth={AUTH_COOKIE}",
}

# --- Thread-Safe Cache ---
folder_cache = {}
cache_lock = threading.Lock()

def get_folder_contents(parent_id):
    """Fetches and caches folder contents in a thread-safe manner."""
    with cache_lock:
        if parent_id in folder_cache:
            return folder_cache[parent_id]
    try:
        params = {"parent": parent_id} if parent_id is not None else {}
        response = session.get(API_URL, headers=BASE_HEADERS, params=params)
        response.raise_for_status()
        items = {item['name']: item for item in response.json().get("items", [])}
        with cache_lock:
            folder_cache[parent_id] = items
        return items
    except requests.exceptions.RequestException:
        return {}

def execute_task(local_path, parent_task_future, is_folder):
    """
    Waits for its parent folder to be created, then creates/uploads itself.
    Returns a tuple of (status_string, new_item_id).
    """
    try:
        # This is the key change: wait for parent task and get its result tuple
        parent_status, parent_id = parent_task_future.result()

        # If the parent failed, this task must also fail.
        if parent_status.startswith('error'):
            return 'error_parent_failed', None

        name = os.path.basename(local_path)
        folder_contents = get_folder_contents(parent_id)

        # Check for existing item
        for item in folder_contents.values():
            if item['name'] == name and ((is_folder and item.get('type') == '/') or (not is_folder and item.get('type') != '/')):
                return ('folder_skipped', item['id']) if is_folder else ('file_skipped', None)

        # Prepare request data
        data = {"parent": parent_id, "name": name}
        if is_folder:
            data["type"] = "/"
        
        headers = BASE_HEADERS.copy()
        headers["x-data"] = urllib.parse.quote(json.dumps(data), safe=":,/")

        if is_folder:
            response = session.post(API_URL, headers=headers)
            response.raise_for_status()
            info = response.json()
            item_id = info.get("id") or info[0].get("id")
            return 'folder_created', item_id
        else:
            # Stream the upload
            with open(local_path, "rb") as f:
                headers["Content-Type"] = "application/octet-stream"
                response = session.post(API_URL, headers=headers, data=f)
                response.raise_for_status()
            return 'file_uploaded', None

    except Exception:
        return 'error', None

if __name__ == '__main__':
    local_directory = input("Enter the directory to copy: ").strip()
    if not os.path.isdir(local_directory):
        print("Invalid directory path.")
        exit()

    start_time = time.perf_counter()

    print("Scanning directory structure...")
    all_paths = []
    for root, dirs, files in os.walk(local_directory):
        for d in dirs:
            all_paths.append((os.path.join(root, d), True))
        for f in files:
            all_paths.append((os.path.join(root, f), False))

    total_items = len(all_paths) + 1
    print(f"Found {total_items - 1} files and folders to process.")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Map local paths to the future that will create them
        path_to_task_future = {}
        
        # Create a pre-resolved Future for the root's parent (which is None)
        root_parent_future = Future()
        root_parent_future.set_result(('success', None))

        # Submit the root directory creation task
        root_future = executor.submit(execute_task, local_directory, root_parent_future, True)
        path_to_task_future[local_directory] = root_future
        
        all_futures = [root_future]

        for path, is_folder in all_paths:
            parent_path = os.path.dirname(path)
            parent_task_future = path_to_task_future[parent_path]
            
            task_future = executor.submit(execute_task, path, parent_task_future, is_folder)
            
            if is_folder:
                path_to_task_future[path] = task_future

            all_futures.append(task_future)

        results = []
        with tqdm(total=total_items, unit="item", desc="Uploading") as pbar:
            for future in all_futures:
                try:
                    # The result is the tuple (status, id)
                    status, _ = future.result()
                    results.append(status)
                except Exception:
                    results.append('error_unknown')
                pbar.update(1)

    end_time = time.perf_counter()
    duration = end_time - start_time
    stats = Counter(results)
    
    files_uploaded = stats['file_uploaded']
    files_per_second = files_uploaded / duration if duration > 0 else 0

    print("\n--- Operation Summary ---")
    print(f"Folders Created: {stats['folder_created']}")
    print(f"Files Uploaded:  {files_uploaded}")
    print(f"Folders Skipped: {stats['folder_skipped']} (already existed)")
    print(f"Files Skipped:   {stats['file_skipped']} (already existed)")
    errors = stats['error'] + stats['error_parent_failed'] + stats['error_unknown']
    if errors > 0:
        print(f"Errors:          {errors}")
    print("-------------------------")
    print(f"Total Time Taken: {duration:.2f} seconds")
    print(f"Average Speed:    {files_per_second:.2f} files/second")
    print("-------------------------")