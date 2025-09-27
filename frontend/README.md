# Pharmacy Management System - Frontend

A modern, responsive web application for managing pharmacy operations including inventory, billing, and analytics.

## Features

### 🔐 Authentication
- Secure login system with JWT tokens
- Admin credentials: `admin` / `Admin@123`
- Role-based access control

### 📊 Dashboard
- Real-time sales statistics
- Seasonal medicine sales charts
- Recent sales overview
- CSV data upload for seasonal analysis
- Low stock alerts

### 📦 Inventory Management
- Complete medicine catalog
- Stock level monitoring
- Add/Edit/Delete medicines
- Reorder level alerts
- Search and filter functionality

### 💰 Billing System
- Point-of-sale interface
- Multiple payment methods
- Real-time bill calculation
- Invoice generation
- Stock deduction on sale

### 📈 Analytics & Reports
- Seasonal sales analysis
- Medicine category distribution
- Seasonal recommendations
- Historical data visualization

## Technology Stack

- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **UI Framework**: Bootstrap 5
- **Charts**: Chart.js
- **Icons**: Font Awesome
- **HTTP Client**: Fetch API
- **Container**: Nginx

## File Structure

```
frontend/
├── index.html          # Main application HTML
├── styles.css          # Custom CSS styles
├── app.js             # JavaScript application logic
├── Dockerfile         # Docker configuration
├── nginx.conf         # Nginx server configuration
└── README.md          # This file
```

## Getting Started

### Using Docker (Recommended)

1. Navigate to the project root directory
2. Run the application:
   ```bash
   docker-compose up --build
   ```
3. Access the application at `http://localhost:3000`

### Manual Setup

1. Serve the files using any web server (e.g., Python's http.server, Node.js http-server)
2. Ensure the backend API is running on `http://localhost:8000`
3. Open `index.html` in a web browser

## Usage Guide

### Login
- Use the provided admin credentials to access the system
- The system will remember your session using JWT tokens

### Dashboard
- View real-time statistics and charts
- Upload CSV files with sales data for seasonal analysis
- Download the sample CSV file to understand the expected format

### Inventory Management
- Add new medicines with complete details
- Edit existing medicine information
- Monitor stock levels and reorder points
- Search and filter medicines

### Billing
- Select medicines from the dropdown
- Add quantities to the bill
- Choose payment method
- Process sales and generate invoices

### Analytics
- View seasonal sales patterns
- Analyze medicine category distribution
- Get seasonal recommendations based on historical data

## CSV Data Format

The system accepts CSV files with the following columns:
- `Date`: Sale date (YYYY-MM-DD)
- `MedicineName`: Name of the medicine
- `Category`: Medicine category
- `Quantity`: Quantity sold
- `UnitPrice`: Price per unit
- `TotalPrice`: Total sale amount
- `Season`: Season (Winter, Spring, Summer, Monsoon)
- `Month`: Month number (1-12)

## API Integration

The frontend communicates with the backend API through REST endpoints:
- Authentication: `/api/auth/login`
- Medicines: `/api/medicines`
- Stock: `/api/stock`
- Sales: `/api/sales`
- Analytics: `/api/analytics/seasonal`
- Dashboard: `/api/dashboard/analytics`

## Responsive Design

The application is fully responsive and works on:
- Desktop computers
- Tablets
- Mobile phones

## Browser Support

- Chrome 60+
- Firefox 55+
- Safari 12+
- Edge 79+

## Security Features

- JWT token-based authentication
- Secure API communication
- Input validation
- XSS protection headers
- CSRF protection

## Performance Optimizations

- Gzip compression
- Static asset caching
- Lazy loading of charts
- Efficient DOM manipulation
- Minimal API calls

## Troubleshooting

### Common Issues

1. **Login fails**: Check if the backend API is running
2. **Charts not loading**: Ensure Chart.js is loaded properly
3. **CSV upload fails**: Verify the CSV format matches the expected structure
4. **API errors**: Check browser console for detailed error messages

### Debug Mode

Open browser developer tools (F12) to view:
- Console logs for debugging
- Network tab for API calls
- Application tab for stored tokens

## Contributing

1. Follow the existing code style
2. Add comments for complex logic
3. Test all functionality before submitting
4. Update documentation as needed

## License

This project is part of the Pharmacy Management System and follows the same license terms.
