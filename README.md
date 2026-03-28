# ⚡ Nothing All Rounder - Optimized Data Bot

A lightning-fast Telegram bot built with **Telethon** and **Python** for automated data generation, user management, and real-time Gmail code forwarding.

## 🚀 Features

* **Data Generation:** Instant generation of Phone Numbers, Emails, and Names from a shared administrative pool.
* **Gmail Forwarder:** Automatically monitors `@GmailBot` and forwards verification codes to authorized users in real-time.
* **Admin Control:** Exclusive administrative rights to upload data files (`.txt`), manage user access, and monitor bot status.
* **Multi-Language Support:** Regex patterns optimized to detect verification codes in multiple languages including English, Russian, Turkish, Spanish, Japanese, and Arabic.
* **Secure Config:** Built-in support for `.env` files to keep your API tokens and hashes safe from public exposure.

## 🛠️ Installation

1.  **Clone the Repository:**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/nothing-all-rounder.git](https://github.com/YOUR_USERNAME/nothing-all-rounder.git)
    cd nothing-all-rounder
    ```

2.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment Variables:**
    Create a file named `.env` in the root directory and add your credentials:
    ```env
    TG_BOT_TOKEN=your_bot_token
    TELETHON_API_ID=your_api_id
    TELETHON_API_HASH=your_api_hash
    ADMIN_USER_ID=your_telegram_id
    FORWARD_CHAT_ID=your_telegram_id
    ```

## 📖 Usage

1.  **Start the Bot:**
    ```bash
    python allinonefinal.py
    ```
2.  **Authentication:** On the first run, the Gmail Forwarder will prompt you for your phone number and OTP to authorize the Telethon client.
3.  **Admin Commands:**
    * `/start` - Open the admin control panel.
    * `/add <user_id>` - Grant a user access to the generator.
    * `Upload Data` - Send a `.txt` file containing numbers or emails to update the shared pool.

## 🛡️ Security Note
This repository includes a `.gitignore` file to ensure that your `.env`, `.session`, and private data files are never uploaded to GitHub. **Never share your `.env` file with anyone.**

## 👤 Author
* **Aksha**