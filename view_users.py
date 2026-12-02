#!/usr/bin/env python3
"""
AgroVision AI — Developer & Admin User Console
Run this script anytime to inspect all registered users, their login records,
and their total tomato leaf disease scans directly from SQLite (agrovision.db).

Usage:
    python view_users.py
    python view_users.py --export
"""

import sys
import os
import csv
import sqlite3
from config import Config

def get_db_connection():
    if not os.path.exists(Config.DATABASE_PATH):
        print(f"[ERROR] Database file not found at: {Config.DATABASE_PATH}")
        sys.exit(1)
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def print_user_table(export_csv=False):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Query all users and count their scans
    cursor.execute('''
        SELECT 
            u.id,
            u.full_name,
            u.email,
            u.created_at,
            u.last_login,
            COUNT(h.id) as scan_count
        FROM users u
        LEFT JOIN analysis_history h ON u.id = h.user_id
        GROUP BY u.id
        ORDER BY u.id ASC
    ''')
    users = cursor.fetchall()

    cursor.execute('SELECT COUNT(*) FROM analysis_history')
    total_scans = cursor.fetchone()[0]

    conn.close()

    print("\n" + "=" * 94)
    print("           AGROVISION AI -- DEVELOPER & ADMIN USER CONSOLE (PRIVATE)")
    print("=" * 94)
    print(f" Database: {os.path.abspath(Config.DATABASE_PATH)}")
    print(f" Total Registered Accounts: {len(users)} | Total Lifetime Leaf Scans: {total_scans}")
    print("-" * 94)

    if not users:
        print(" [INFO] No user accounts registered yet. Register an account at http://localhost:5000/register")
        print("=" * 94 + "\n")
        return

    # Table Header
    header = f"{'ID':<4} | {'Full Name':<20} | {'Email Address':<28} | {'Registered Date':<19} | {'Scans':<5}"
    print(header)
    print("-" * 94)

    for u in users:
        uid = f"#{u['id']}"
        name = u['full_name'][:19]
        email = u['email'][:27]
        registered = u['created_at'][:19] if u['created_at'] else 'N/A'
        scans = str(u['scan_count'])
        print(f"{uid:<4} | {name:<20} | {email:<28} | {registered:<19} | {scans:<5}")

    print("=" * 94)
    print(" [TIPS FOR DEVELOPER / VIVA EXAMINER]:")
    print(" 1. Passwords are protected using salted SHA-256 PBKDF2 hash (never stored plain text).")
    print(" 2. To query raw SQL via SQLite CLI:")
    print('    sqlite3 agrovision.db "SELECT id, full_name, email, created_at, last_login FROM users;"')
    print(" 3. To view in browser (with developer key):")
    print("    http://127.0.0.1:5000/admin/users?key=agroadmin2026")
    print("=" * 94 + "\n")

    if export_csv or '--export' in sys.argv:
        csv_file = "users_report.csv"
        with open(csv_file, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['ID', 'Full Name', 'Email', 'Registered At', 'Last Login', 'Scans Count'])
            for u in users:
                writer.writerow([u['id'], u['full_name'], u['email'], u['created_at'], u['last_login'], u['scan_count']])
        print(f"[SUCCESS] Exported {len(users)} user record(s) to CSV file: {os.path.abspath(csv_file)}\n")

if __name__ == '__main__':
    export_flag = '--export' in sys.argv
    print_user_table(export_csv=export_flag)
