# Pharmacy Database Management System - User Manual

## Table of Contents

1. [Getting Started](#getting-started)
2. [Login & Authentication](#login--authentication)
3. [Dashboard Overview](#dashboard-overview)
4. [Medicine Management](#medicine-management)
5. [Stock Management](#stock-management)
6. [Sales & POS](#sales--pos)
7. [Analytics & Reports](#analytics--reports)
8. [Six Sigma Reports](#six-sigma-reports)
9. [Alerts & Notifications](#alerts--notifications)
10. [User Management](#user-management)
11. [Troubleshooting](#troubleshooting)

## Getting Started

### System Requirements
- Modern web browser (Chrome, Firefox, Safari, Edge)
- Internet connection
- Screen resolution: 1024x768 or higher

### Accessing the System
1. Open your web browser
2. Navigate to: `http://127.0.0.1:5173`
3. The login page will appear

## Login & Authentication

### Default Credentials
- **Username**: `admin`
- **Password**: `Admin@123`

### Login Process
1. Enter your username in the "Username" field
2. Enter your password in the "Password" field
3. Click the "Login" button
4. You will be redirected to the dashboard upon successful authentication

### User Roles
- **Admin**: Full system access, user management, all reports
- **Pharmacist**: Medicine management, stock operations, sales, reports
- **Cashier**: Sales operations, basic stock viewing

## Dashboard Overview

### Main Navigation
The dashboard provides access to all system features through a sidebar navigation:

- 🏠 **Dashboard**: Overview and analytics
- 💊 **Medicines**: Medicine catalog management
- 📦 **Stock**: Inventory management
- 🛒 **Sales**: Point of sale system
- 📊 **Analytics**: Business intelligence reports
- 📈 **Six Sigma**: Quality control reports
- ⚠️ **Alerts**: System notifications
- 👥 **Users**: User management (Admin only)

### Dashboard Widgets
- **Total Medicines**: Count of medicines in catalog
- **Total Stock**: Total inventory quantity
- **Total Sales**: Number of sales transactions
- **Revenue**: Total sales revenue
- **Low Stock Alerts**: Items needing reorder
- **Expiring Soon**: Items approaching expiry

## Medicine Management

### Adding New Medicines
1. Navigate to **Medicines** section
2. Click **"Add New Medicine"** button
3. Fill in the form:
   - **Name**: Medicine name (required)
   - **Generic Name**: Generic drug name
   - **Brand**: Brand/manufacturer name
   - **Price**: Selling price (required)
4. Click **"Save"** to add the medicine

### Viewing Medicines
- The medicines list shows all available medicines
- Use the search bar to find specific medicines
- Click on a medicine to view details
- Use pagination to navigate through large lists

### Editing Medicines
1. Find the medicine in the list
2. Click the **"Edit"** button
3. Modify the required fields
4. Click **"Update"** to save changes

## Stock Management

### Viewing Stock
1. Navigate to **Stock** section
2. View current inventory levels
3. Check batch numbers and expiry dates
4. Monitor reorder levels

### Adding Stock (Restocking)
1. Click **"Add Stock"** button
2. Fill in the restock form:
   - **Medicine**: Select from dropdown
   - **Supplier**: Choose supplier
   - **Batch Number**: Enter batch identifier
   - **Quantity**: Number of units
   - **Reorder Level**: Minimum stock level
   - **Expiry Date**: Expiration date
   - **Unit Cost**: Cost per unit
3. Click **"Add Stock"** to complete

### Stock Alerts
- **Low Stock**: Items below reorder level
- **Expiring Soon**: Items expiring within 30 days
- **Out of Stock**: Items with zero quantity

## Sales & POS

### Creating a Sale
1. Navigate to **Sales** section
2. Click **"New Sale"** button
3. Add items to the sale:
   - Search and select medicines
   - Enter quantities
   - System calculates totals automatically
4. Select payment method:
   - Cash
   - Card
   - Insurance
5. Click **"Complete Sale"** to finalize

### Sale Features
- **Automatic Calculations**: Prices and totals calculated automatically
- **Stock Updates**: Inventory updated in real-time
- **Invoice Generation**: Automatic invoice number assignment
- **Payment Tracking**: Multiple payment methods supported

### Viewing Sales History
- Access complete sales history
- Filter by date range
- View individual sale details
- Export sales data

## Analytics & Reports

### Analytics Dashboard
Access comprehensive business analytics:

#### Summary Analytics
- Total medicines, stock, and sales
- Revenue metrics
- Alert summaries

#### Pareto Analysis
- Top 20% of medicines generating 80% of revenue
- Performance ranking of medicines
- Revenue concentration analysis

#### Daily Sales
- Daily sales trends
- Revenue patterns
- Seasonal analysis

#### Medicine Performance
- Individual medicine sales performance
- Profitability analysis
- Demand patterns

### Report Features
- **Interactive Charts**: Click and hover for details
- **Date Filtering**: Custom date ranges
- **Export Options**: Download reports as needed
- **Real-time Updates**: Live data refresh

## Six Sigma Reports

### Control Charts
Monitor process stability and quality:
1. Navigate to **Six Sigma** section
2. Select a medicine from the dropdown
3. Choose analysis period (days)
4. Click **"Generate Control Chart"**
5. Review the chart for:
   - Process stability
   - Out-of-control points
   - Control limits

### Histograms
Analyze demand distribution patterns:
1. Select medicine and time period
2. Click **"Generate Histogram"**
3. Review distribution characteristics:
   - Normal vs. skewed distribution
   - Central tendency
   - Variability measures

### Boxplots
Identify outliers and distribution spread:
1. Generate boxplot for selected medicine
2. Analyze:
   - Median and quartiles
   - Outlier identification
   - Distribution spread

### Process Capability
Assess process performance:
1. Generate capability analysis
2. Review metrics:
   - **Cp**: Process capability index
   - **Cpk**: Process capability index (centered)
   - **Assessment**: Capable/Marginal/Incapable
3. Follow recommendations for improvement

## Alerts & Notifications

### Alert Types

#### Reorder Alerts
- Medicines below reorder level
- Automatic notifications
- Quick reorder actions

#### Expiry Alerts
- Items expiring within 30 days
- Batch-specific warnings
- FIFO (First In, First Out) recommendations

#### Low Stock Alerts
- Critical stock levels
- Urgent reorder requirements
- Priority notifications

### Managing Alerts
1. Navigate to **Alerts** section
2. Review all active alerts
3. Take appropriate actions:
   - Reorder medicines
   - Adjust stock levels
   - Update reorder points

## User Management (Admin Only)

### Adding New Users
1. Navigate to **Users** section
2. Click **"Add User"** button
3. Fill in user details:
   - Username (unique)
   - Password
   - First Name, Last Name
   - Role (Admin/Pharmacist/Cashier)
   - Email address
4. Click **"Create User"**

### Managing Users
- View all system users
- Edit user information
- Deactivate/reactivate users
- Reset passwords

### Role Permissions
- **Admin**: Full system access
- **Pharmacist**: Medicine and stock management, sales, reports
- **Cashier**: Sales operations, basic stock viewing

## Troubleshooting

### Common Issues

#### Login Problems
- **Issue**: Cannot log in
- **Solution**: Verify username and password, check caps lock
- **Default**: Username: `admin`, Password: `Admin@123`

#### Reports Not Loading
- **Issue**: Six Sigma reports show errors
- **Solution**: Ensure sufficient sales data exists, try different medicine IDs

#### Slow Performance
- **Issue**: System running slowly
- **Solution**: Clear browser cache, check internet connection

#### Data Not Saving
- **Issue**: Changes not persisting
- **Solution**: Check internet connection, refresh page, try again

### Browser Compatibility
- **Recommended**: Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
- **JavaScript**: Must be enabled
- **Cookies**: Required for session management

### Getting Help
1. Check this user manual
2. Review system alerts and notifications
3. Contact system administrator
4. Check browser console for error messages

## Best Practices

### Data Entry
- Always verify medicine names and prices
- Use consistent naming conventions
- Keep batch numbers unique
- Set appropriate reorder levels

### Stock Management
- Regular stock audits
- Monitor expiry dates
- Follow FIFO principles
- Maintain accurate reorder levels

### Sales Operations
- Verify quantities before completing sales
- Check payment method accuracy
- Maintain receipt records
- Regular cash reconciliation

### Reporting
- Generate reports regularly
- Monitor Six Sigma metrics
- Act on alert notifications
- Review analytics trends

## Keyboard Shortcuts

- **Ctrl + S**: Save current form
- **Ctrl + N**: New record
- **Ctrl + F**: Search/filter
- **Esc**: Cancel current operation
- **Enter**: Submit form

## System Updates

The system automatically updates in real-time. No manual refresh required for:
- Stock level changes
- New sales transactions
- Alert notifications
- Analytics updates

---

*User Manual v1.0 - January 2025*

For technical support or additional assistance, please contact your system administrator.
