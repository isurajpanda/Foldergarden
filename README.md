# 🌳 **FolderGarden – FileGarden Folder Uploader (v1)**  
**Upload entire directories—including nested subfolders and files—directly into FileGarden in one go!**

<p align="center">
  <img src="https://img.shields.io/badge/Version-v1-blueviolet?style=for-the-badge">
  <img src="https://img.shields.io/badge/Welcome-PRs%20Open-brightgreen?style=for-the-badge">
  <img src="https://img.shields.io/badge/License-Apache%202.0-orange?style=for-the-badge">
  <img src="https://img.shields.io/badge/Python-3.10+-yellow?style=for-the-badge">
</p>

---

## 🚀 **What is FolderGarden?**

**FolderGarden** is a Python utility that allows you to **upload complete folder structures** to **FileGarden** — including subfolders and files — without having to upload items manually one by one.

It reproduces your entire local folder hierarchy **exactly** on your FileGarden account, supports multi-thread uploads, retries, caching, and blazing fast parallel operations.

---

## ✨ **Features**

🌿 Upload **entire folders recursively**  
⚡ Up to **50 concurrent upload threads**  
🧠 Smart caching to prevent re-uploading existing files/folders  
🔁 Automatic retry logic  
📦 Supports large folders with thousands of files  
🖼 Perfect for image galleries, file archives, static libraries, ebooks, etc.

---

## 🛠 **Requirements**

- Python **3.10+**
- Dependencies (auto-installed):  
  `requests`, `tqdm`, `urllib3`

Install with:

```bash
pip install requests tqdm urllib3
```

---

## 🔑 **Finding Your FileGarden Credentials**

FolderGarden needs two values:

---

### **1️⃣ USER ID (from URL)**  

1. Log into **https://filegarden.com**  
2. Navigate to your files  
3. Look at the URL →  
   ```
   https://filegarden.com/users/<YOUR_USER_ID>/files
   ```
4. The long string after `/users/` is your **USER_ID**

**Example:**

```
https://filegarden.com/users/69197afa9d57447224cf32bf/files
                               └───────────────┘
                                This is your USER_ID
```

---

### **2️⃣ AUTH COOKIE (from Developer Tools)**  

1. Open **Developer Tools** (`F12`)  
2. Go to **Application → Cookies → filegarden.com**  
3. Look for a cookie named:
   ```
   auth
   ```
4. Copy its **Value**

Place these inside the script:

```python
AUTH_COOKIE = "YOUR_AUTH_COOKIE_HERE"
USER_ID = "YOUR_USER_ID_HERE"
```

---

## 📂 **How Folder Uploading Works**

FolderGarden:

1. Creates the **root folder** on FileGarden  
2. Scans all local subfolders and files  
3. Uploads folders *first* to preserve structure  
4. Uploads files into their correct remote folders  
5. Automatically skips already existing files/folders  
6. Displays a progress bar and full summary

This is perfect for:

- Photo galleries  
- Static website assets  
- Ebook libraries  
- Media collections  
- Backups  
- Large project directories  

---

## ▶️ **Usage**

### **1. Add your credentials**

Edit the script:

```python
AUTH_COOKIE = "your_cookie_here"
USER_ID = "your_user_id_here"
```

---

### **2. Run the script**

```bash
python foldergarden.py
```

---

### **3. Enter the folder you want to upload**

Example:

```
Enter the local directory to copy: C:/Users/You/Pictures/Holiday/
```

FolderGarden will then:

✔ Create folders  
✔ Upload files  
✔ Skip existing items  
✔ Show statistics  

---

## 📊 **Example Output**

```
Scanning directory structure...
Found 428 files and folders to process.

Uploading: 100%|██████████████████| 429/429 items

--- Operation Summary ---
Folders Created: 34
Files Uploaded:  217
Folders Skipped: 10
Files Skipped:   167
Total Time Taken: 18.44 seconds
Average Speed:    11.77 files/second
-------------------------
```

---

## 🧩 **Project Structure**

```
foldergarden/
  ├─ foldergarden.py
  ├─ README.md
  └─ LICENSE (Apache 2.0)
```

---

## 🤝 **Contributing (PRs Welcome!)**

Contributions are welcome!  
You can submit:

- Bug fixes  
- Performance improvements  
- Features  
- Documentation updates  

This is **v1**, so feedback and PRs are highly appreciated.

---

## 📜 **License**

This project is licensed under the **Apache 2.0 License**.

---

## ⭐ **Support**

If this tool helps you, consider giving it a ⭐ or sharing!  
Happy uploading 🌱🚀
