# Pharmacy DBMS - Technical Documentation

## API Documentation

### Authentication Endpoints

#### POST /api/auth/login
**Description**: User authentication endpoint
**Request Body**:
```json
{
  "username": "admin",
  "password": "Admin@123"
}
```
**Response**:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

### Core CRUD Endpoints

#### GET /api/medicines
**Description**: Retrieve all medicines
**Headers**: `Authorization: Bearer <token>`
**Response**:
```json
[
  {
    "MedicineID": 1,
    "Name": "Paracetamol 500mg",
    "GenericName": "Paracetamol",
    "Brand": "Generic",
    "Price": 2.50
  }
]
```

#### POST /api/medicines
**Description**: Add new medicine
**Headers**: `Authorization: Bearer <token>`
**Request Body**:
```json
{
  "Name": "New Medicine",
  "GenericName": "Generic Name",
  "Brand": "Brand Name",
  "Price": 10.00
}
```

#### GET /api/stock
**Description**: Retrieve all stock items
**Headers**: `Authorization: Bearer <token>`

#### POST /api/stock/restock
**Description**: Add stock to inventory
**Headers**: `Authorization: Bearer <token>`
**Request Body**:
```json
{
  "MedicineID": 1,
  "SupplierID": 1,
  "BatchNumber": "BATCH001",
  "Quantity": 100,
  "ReorderLevel": 20,
  "ExpiryDate": "2026-12-31",
  "UnitCost": 2.00
}
```

### Analytics Endpoints

#### GET /api/analytics/summary
**Description**: Get overall analytics summary
**Headers**: `Authorization: Bearer <token>`
**Response**:
```json
{
  "total_medicines": 10,
  "total_stock": 1500,
  "total_sales": 184,
  "revenue": 15000.00,
  "low_stock_items": 5,
  "expiring_soon": 3
}
```

#### GET /api/analytics/pareto
**Description**: Pareto analysis of top-selling medicines
**Headers**: `Authorization: Bearer <token>`
**Query Parameters**: `days=30&limit=10`

### Six Sigma Endpoints

#### GET /api/sixsigma/control-chart
**Description**: Generate control chart for medicine demand
**Headers**: `Authorization: Bearer <token>`
**Query Parameters**: `medicine_id=1&days=30`
**Response**:
```json
{
  "chart_image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
  "statistics": {
    "mean_demand": 11.75,
    "std_demand": 5.2,
    "upper_control_limit": 27.35,
    "lower_control_limit": 0.0,
    "out_of_control_points": 2,
    "total_data_points": 30
  }
}
```

#### GET /api/sixsigma/histogram
**Description**: Generate histogram for demand distribution
**Headers**: `Authorization: Bearer <token>`
**Query Parameters**: `medicine_id=1&days=30&bins=10`

#### GET /api/sixsigma/boxplot
**Description**: Generate boxplot for demand analysis
**Headers**: `Authorization: Bearer <token>`
**Query Parameters**: `medicine_id=1&days=30`

#### GET /api/sixsigma/process-capability
**Description**: Calculate process capability metrics
**Headers**: `Authorization: Bearer <token>`
**Query Parameters**: `medicine_id=1&days=30&target_demand=10&tolerance=5`

### Alerts Endpoints

#### GET /api/alerts/all
**Description**: Get all system alerts
**Headers**: `Authorization: Bearer <token>`
**Response**:
```json
{
  "reorder_alerts": [
    {
      "MedicineID": 1,
      "Name": "Paracetamol 500mg",
      "CurrentStock": 5,
      "ReorderLevel": 20
    }
  ],
  "expiry_alerts": [
    {
      "StockID": 1,
      "MedicineName": "Medicine A",
      "ExpiryDate": "2025-02-15",
      "DaysUntilExpiry": 30
    }
  ]
}
```

## Database Schema

### Users Table
```sql
CREATE TABLE Users (
    EmployeeID INTEGER PRIMARY KEY AUTOINCREMENT,
    Username VARCHAR(100) UNIQUE NOT NULL,
    PasswordHash VARCHAR(200) NOT NULL,
    FirstName VARCHAR(100),
    LastName VARCHAR(100),
    Role VARCHAR(50) NOT NULL,
    is_active TINYINT DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Medicine Table
```sql
CREATE TABLE Medicine (
    MedicineID INTEGER PRIMARY KEY AUTOINCREMENT,
    Name VARCHAR(255) NOT NULL,
    GenericName VARCHAR(255),
    Brand VARCHAR(200),
    Price REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Stock Table
```sql
CREATE TABLE Stock (
    StockID INTEGER PRIMARY KEY AUTOINCREMENT,
    MedicineID INTEGER NOT NULL,
    SupplierID INTEGER NOT NULL,
    BatchNumber VARCHAR(100) NOT NULL,
    QuantityAvailable INTEGER NOT NULL DEFAULT 0,
    ReorderLevel INTEGER NOT NULL DEFAULT 10,
    ExpiryDate TEXT,
    UnitCost REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (MedicineID) REFERENCES Medicine(MedicineID),
    FOREIGN KEY (SupplierID) REFERENCES Suppliers(SupplierID)
);
```

### Sales Table
```sql
CREATE TABLE Sales (
    SalesID INTEGER PRIMARY KEY AUTOINCREMENT,
    InvoiceNumber VARCHAR(100) UNIQUE NOT NULL,
    TotalAmount REAL NOT NULL,
    CreatedAt TEXT,
    FOREIGN KEY (PharmacyID) REFERENCES Pharmacy(PharmacyID),
    FOREIGN KEY (EmployeeID) REFERENCES Users(EmployeeID),
    FOREIGN KEY (PatientID) REFERENCES Patients(PatientID)
);
```

## Configuration

### Environment Variables
```bash
# Database Configuration
DATABASE_URL=sqlite:///./dev.db

# JWT Configuration
JWT_SECRET_KEY=supersecret_change_me
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# CORS Configuration
ALLOWED_ORIGINS=*
```

### Backend Configuration (config.py)
```python
class Settings(BaseModel):
    database_url: str = "sqlite:///./dev.db"
    jwt_secret_key: str = "change_me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
```

## Security Implementation

### Authentication Flow
1. User submits credentials to `/api/auth/login`
2. Server validates credentials against database
3. JWT token generated with user role information
4. Token returned to client
5. Client includes token in subsequent requests
6. Server validates token and extracts user information

### Role-Based Access Control
```python
def require_roles(*roles: str):
    def checker(user: dict = Depends(get_current_user)):
        if roles and user.get("role") not in roles:
            raise HTTPException(status_code=403, detail="Insufficient role")
        return user
    return checker
```

### Password Security
- Passwords hashed using bcrypt
- Salt rounds: 12
- No plain text password storage

## Error Handling

### HTTP Status Codes
- `200`: Success
- `201`: Created
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `500`: Internal Server Error

### Error Response Format
```json
{
  "detail": "Error message description"
}
```

## Performance Optimization

### Database Optimization
- Indexes on frequently queried columns
- Foreign key constraints for data integrity
- Connection pooling for production

### API Optimization
- Async/await for I/O operations
- Response caching for static data
- Pagination for large datasets

### Frontend Optimization
- Lazy loading of components
- Image optimization
- CDN usage for static assets

## Monitoring & Logging

### Health Check Endpoint
```
GET /health
Response: {"status": "ok"}
```

### Logging Configuration
- Request/response logging
- Error tracking
- Performance metrics
- Security event logging

## Deployment Architecture

### Development Setup
```
Frontend (Port 5173) ←→ Backend (Port 8000) ←→ SQLite Database
```

### Production Setup
```
Nginx (Port 80) ←→ Gunicorn (Port 8000) ←→ PostgreSQL (Port 5432)
```

### Docker Configuration
```yaml
version: '3.9'
services:
  api:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://user:pass@db:5432/pharmacy
      
  frontend:
    build: ./frontend
    ports:
      - "80:80"
      
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: pharmacy
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
```

## Testing Strategy

### Unit Tests
- Authentication functions
- Database operations
- Business logic validation

### Integration Tests
- API endpoint testing
- Database transaction testing
- End-to-end workflow testing

### Test Data Management
- Isolated test database
- Fixture-based test data
- Cleanup after each test

## Backup & Recovery

### Database Backup
```python
def backup_database():
    # Create timestamped backup
    backup_file = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    shutil.copy2("dev.db", f"backups/{backup_file}")
```

### Recovery Procedures
1. Stop application services
2. Restore database from backup
3. Verify data integrity
4. Restart services
5. Run health checks

## Troubleshooting Guide

### Common Issues

#### Database Connection Errors
- Check database file permissions
- Verify connection string
- Ensure database file exists

#### Authentication Failures
- Verify JWT secret key
- Check token expiration
- Validate user credentials

#### Chart Generation Issues
- Ensure matplotlib backend is set to 'Agg'
- Check data availability for reports
- Verify numpy/scipy installations

### Debug Mode
```bash
# Enable debug logging
export DEBUG=true
python -m uvicorn app.main:app --reload --log-level debug
```

## API Rate Limiting

### Implementation
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@limiter.limit("10/minute")
@router.get("/api/analytics/summary")
def get_analytics():
    # Endpoint implementation
```

## Data Validation

### Pydantic Models
```python
class MedicineCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    generic_name: Optional[str] = Field(None, max_length=255)
    brand: Optional[str] = Field(None, max_length=200)
    price: float = Field(..., gt=0)
```

### Input Sanitization
- SQL injection prevention
- XSS protection
- Input length validation
- Type checking

---

*Technical Documentation v1.0 - January 2025*
