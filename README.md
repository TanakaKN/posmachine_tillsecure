# TillSecure 🧾🔐  
A role-based Point of Sale (POS) and shop management system built with Django.

---

## 📌 Overview

**TillSecure** is a secure, role-driven POS platform designed for small to medium retail shops.  
It enforces **clear separation of duties**, **full audit trails**, and **real-time stock control**, while remaining simple to operate at the teller level.

The system supports:
- Multiple shops
- Role-based dashboards
- Inventory & price management
- Sales tracking and reversals
- Security verification at exit
- Full user lifecycle management

---

## 🧑‍💼 User Roles & Permissions

| Role | Description |
|-----|------------|
| **Platform Owner** | Global system overview (shops, users, revenue) |
| **Shop Owner** | Full control of a shop (staff, inventory, sales, reversals) |
| **Teller** | Performs sales using POS interface |
| **Security** | Verifies transactions against items leaving the shop |

---

## 🏗️ System Architecture

### Core Apps
- **accounts** – User profiles & role management
- **shops** – Shops, products, inventory, transactions
- **dashboard** – Role-specific dashboards & workflows

---

## 📦 Inventory Management (Shop Owner)

- Add new products with:
  - Name
  - Price
  - Initial stock quantity
- Adjust stock quantities manually (+ / −)
- Update product prices
- Soft-deactivate products (no longer sold)
- Automatic stock deduction on sale
- Automatic stock restoration on sale reversal
- Full **StockLog audit trail** for:
  - Adds
  - Adjustments
  - Sales
  - Removals
  - Reversals

---

## 💰 Sales & POS Flow (Teller)

- Simple POS interface
- Add/remove items to cart
- Quantity adjustment
- Sale completion creates:
  - Transaction record
  - Transaction items
  - Automatic stock deduction
- Teller cannot:
  - Modify prices
  - Delete products
  - Reverse transactions

---

## 📊 Sales Reporting (Shop Owner)

### Daily Sales Breakdown
1. **By Shop**
2. **By Teller**
3. **By Transaction**

For each transaction:
- View transaction details (items, quantities, prices)
- Reverse transaction (with confirmation)

### Reversal Logic
- Restores product stock
- Logs reversal in StockLog
- Removes transaction from sales totals
- Maintains full audit integrity

---

## 🔁 Transaction Reversal Safety

- Only **Shop Owners** can reverse transactions
- Reversal actions:
  - Restore inventory
  - Update sales totals
  - Log action with timestamp and user
- Teller and Security roles cannot reverse sales

---

## 🛡️ Security Verification

- Security staff view latest transactions
- Each transaction can be:
  - Verified
  - Flagged
- Verification is permanently linked to the transaction

---

## 👥 Staff Management (Shop Owner)

### Staff Creation
- Create staff with roles:
  - Teller
  - Security
  - Secondary Shop Owner
- Auto-generated:
  - Username
  - Password
- One-time credentials displayed after creation
- New users are forced to change password on first login

### Staff Deletion (Full Cascade)
- Shop Owners can delete staff users
- Deletion:
  - Removes User
  - Removes UserProfile
  - Removes Shop memberships
  - Cascades related data safely
- **Protected users**:
  - Primary shop owner cannot be deleted
  - Shop owner cannot delete themselves

---

## 🔐 Authentication & UX

- Login page includes:
  - Login form
  - Link back to public landing page
- Role-based dashboard routing after login
- Clear permission guards on all protected views

---

## 🗂️ Data Integrity & Auditability

- Strict foreign key relationships
- Cascading deletes where appropriate
- PROTECT used where historical accuracy is required
- Full stock and sales audit trails preserved

---

## ⚙️ Tech Stack

- **Backend**: Django 5.x
- **Database**: SQLite (development)
- **Auth**: Django auth + custom UserProfile
- **Frontend**: Django templates (server-rendered)
- **Session Cart**: Django sessions

---

## 🚀 Project Status

**Snapshot:** `AdminDone` ✅  
Core admin, inventory, sales, and staff features are complete and stable.

Upcoming work may include:
- UI/UX refinements
- Reports export
- Multi-day sales analytics
- Notifications
- API layer

---

## 📄 License

This project is currently under active development and not yet licensed for commercial use.

---

## 🙌 Author

Built with focus on **control, accountability, and simplicity**.

