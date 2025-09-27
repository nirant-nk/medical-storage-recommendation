// Global variables
let currentUser = null;
let authToken = null;
let medicines = [];
let stock = [];
let billItems = [];
let seasonalData = [];

// API Configuration
const API_BASE_URL = 'http://127.0.0.1:8004/api';

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    // Check if user is already logged in
    const token = localStorage.getItem('authToken');
    if (token) {
        authToken = token;
        showMainApp();
        loadDashboardData();
    } else {
        showLoginPage();
    }

    // Setup event listeners
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    // Login form
    document.getElementById('loginForm').addEventListener('submit', handleLogin);
    
    // Inventory search
    document.getElementById('inventorySearch').addEventListener('input', searchInventory);
    
    // CSV file upload
    document.getElementById('csvFile').addEventListener('change', handleCSVUpload);
}

// Authentication Functions
async function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    try {
        const formData = new FormData();
        formData.append('username', username);
        formData.append('password', password);
        
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            authToken = data.access_token;
            localStorage.setItem('authToken', authToken);
            
            // Decode token to get user info
            const payload = JSON.parse(atob(data.access_token.split('.')[1]));
            currentUser = {
                username: payload.sub,
                role: payload.role
            };
            
            showMainApp();
            loadDashboardData();
        } else {
            showAlert('Invalid credentials. Please try again.', 'danger');
        }
    } catch (error) {
        console.error('Login error:', error);
        showAlert('Login failed. Please check your connection.', 'danger');
    }
}

function logout() {
    authToken = null;
    currentUser = null;
    localStorage.removeItem('authToken');
    showLoginPage();
}

function showLoginPage() {
    document.getElementById('loginPage').classList.remove('d-none');
    document.getElementById('mainApp').classList.add('d-none');
}

function showMainApp() {
    document.getElementById('loginPage').classList.add('d-none');
    document.getElementById('mainApp').classList.remove('d-none');
    
    // Update user info
    document.getElementById('userInfo').textContent = `Welcome, ${currentUser.username} (${currentUser.role})`;
}

// Navigation Functions
function showPage(pageName) {
    // Hide all pages
    document.querySelectorAll('.page').forEach(page => {
        page.classList.add('d-none');
    });
    
    // Remove active class from all nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    
    // Show selected page
    document.getElementById(pageName + 'Page').classList.remove('d-none');
    
    // Add active class to selected nav link
    event.target.classList.add('active');
    
    // Load page-specific data
    switch(pageName) {
        case 'dashboard':
            loadDashboardData();
            break;
        case 'inventory':
            loadInventoryData();
            break;
        case 'billing':
            loadBillingData();
            break;
        case 'analytics':
            loadAnalyticsData();
            break;
    }
}

// API Helper Functions
async function apiCall(endpoint, options = {}) {
    const defaultOptions = {
        headers: {
            'Authorization': `Bearer ${authToken}`,
            'Content-Type': 'application/json'
        }
    };
    
    const finalOptions = { ...defaultOptions, ...options };
    
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, finalOptions);
        
        if (response.status === 401) {
            logout();
            return null;
        }
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call error:', error);
        showAlert('API call failed. Please try again.', 'danger');
        return null;
    }
}

// Dashboard Functions
async function loadDashboardData() {
    try {
        const analytics = await apiCall('/dashboard/analytics');
        if (analytics) {
            updateDashboardStats(analytics);
            loadRecentSales(analytics.recent_sales);
        }
        
        const seasonal = await apiCall('/analytics/seasonal');
        if (seasonal) {
            seasonalData = seasonal;
            createSeasonalChart(seasonal);
        }
    } catch (error) {
        console.error('Error loading dashboard data:', error);
    }
}

function updateDashboardStats(analytics) {
    document.getElementById('todaySales').textContent = `₹${analytics.today_sales.toFixed(2)}`;
    document.getElementById('totalMedicines').textContent = analytics.total_medicines;
    document.getElementById('lowStockCount').textContent = analytics.low_stock_count;
    
    // Calculate total revenue (placeholder)
    document.getElementById('totalRevenue').textContent = `₹${analytics.today_sales.toFixed(2)}`;
}

function loadRecentSales(recentSales) {
    const container = document.getElementById('recentSales');
    container.innerHTML = '';
    
    if (recentSales.length === 0) {
        container.innerHTML = '<p class="text-muted">No recent sales</p>';
        return;
    }
    
    recentSales.forEach(sale => {
        const saleItem = document.createElement('div');
        saleItem.className = 'recent-sale-item';
        saleItem.innerHTML = `
            <div class="recent-sale-info">
                <h6>${sale.MedicineNames || 'No medicines'}</h6>
                <p>${new Date(sale.CreatedAt).toLocaleDateString()} - ${sale.ItemCount} item(s)</p>
            </div>
            <div class="recent-sale-amount">₹${sale.TotalAmount.toFixed(2)}</div>
        `;
        container.appendChild(saleItem);
    });
}

function createSeasonalChart(data) {
    const ctx = document.getElementById('seasonalChart').getContext('2d');
    
    // Process data for chart
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const medicineData = {};
    
    data.forEach(item => {
        if (!medicineData[item.MedicineName]) {
            medicineData[item.MedicineName] = new Array(12).fill(0);
        }
        medicineData[item.MedicineName][parseInt(item.Month) - 1] = item.TotalQuantity;
    });
    
    const datasets = Object.keys(medicineData).slice(0, 5).map((medicine, index) => ({
        label: medicine,
        data: medicineData[medicine],
        borderColor: `hsl(${index * 72}, 70%, 50%)`,
        backgroundColor: `hsla(${index * 72}, 70%, 50%, 0.1)`,
        tension: 0.4
    }));
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: months,
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Monthly Sales by Medicine'
                },
                legend: {
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Quantity Sold'
                    }
                }
            }
        }
    });
}

// Inventory Functions
async function loadInventoryData() {
    try {
        const [medicinesData, stockData] = await Promise.all([
            apiCall('/medicines'),
            apiCall('/stock')
        ]);
        
        if (medicinesData && stockData) {
            medicines = medicinesData;
            stock = stockData;
            displayInventory();
        }
    } catch (error) {
        console.error('Error loading inventory data:', error);
    }
}

function displayInventory() {
    const tbody = document.getElementById('inventoryTable');
    tbody.innerHTML = '';
    
    stock.forEach(item => {
        const medicine = medicines.find(m => m.MedicineID === item.MedicineID);
        if (!medicine) return;
        
        const row = document.createElement('tr');
        const isLowStock = item.QuantityAvailable <= item.ReorderLevel;
        
        row.innerHTML = `
            <td>
                <strong>${medicine.Name}</strong>
                ${isLowStock ? '<span class="low-stock ms-2">Low Stock</span>' : ''}
            </td>
            <td>${medicine.Category || 'N/A'}</td>
            <td>${item.QuantityAvailable}</td>
            <td>${item.ReorderLevel}</td>
            <td>₹${medicine.Price.toFixed(2)}</td>
            <td>${item.ExpiryDate || 'N/A'}</td>
            <td>
                <button class="btn btn-sm btn-primary me-1" onclick="editMedicine(${medicine.MedicineID})">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-warning me-1" onclick="restockMedicine(${item.StockID})">
                    <i class="fas fa-plus"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="deleteMedicine(${medicine.MedicineID})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        `;
        
        if (isLowStock) {
            row.classList.add('table-warning');
        }
        
        tbody.appendChild(row);
    });
}

function searchInventory() {
    const searchTerm = document.getElementById('inventorySearch').value.toLowerCase();
    const rows = document.querySelectorAll('#inventoryTable tr');
    
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(searchTerm) ? '' : 'none';
    });
}

function showAddMedicineModal() {
    const modal = new bootstrap.Modal(document.getElementById('addMedicineModal'));
    modal.show();
}

function showEditMedicineModal(medicine) {
    document.getElementById('editMedId').value = medicine.MedicineID;
    document.getElementById('editMedName').value = medicine.Name;
    document.getElementById('editMedGeneric').value = medicine.GenericName || '';
    document.getElementById('editMedBrand').value = medicine.Brand || '';
    document.getElementById('editMedCategory').value = medicine.Category || '';
    document.getElementById('editMedDosage').value = medicine.DosageForm || '';
    document.getElementById('editMedStrength').value = medicine.Strength || '';
    document.getElementById('editMedPrice').value = medicine.Price || '';
    document.getElementById('editMedManufacturer').value = medicine.Manufacturer || '';
    document.getElementById('editMedDescription').value = medicine.Description || '';
    
    const modal = new bootstrap.Modal(document.getElementById('editMedicineModal'));
    modal.show();
}

async function saveMedicine() {
    const medicineData = {
        Name: document.getElementById('medName').value,
        GenericName: document.getElementById('medGeneric').value,
        Brand: document.getElementById('medBrand').value,
        Category: document.getElementById('medCategory').value,
        DosageForm: document.getElementById('medDosage').value,
        Strength: document.getElementById('medStrength').value,
        Price: parseFloat(document.getElementById('medPrice').value) || 0,
        Manufacturer: document.getElementById('medManufacturer').value,
        Description: document.getElementById('medDescription').value
    };
    
    try {
        const result = await apiCall('/medicines', {
            method: 'POST',
            body: JSON.stringify(medicineData)
        });
        
        if (result) {
            showAlert('Medicine added successfully!', 'success');
            bootstrap.Modal.getInstance(document.getElementById('addMedicineModal')).hide();
            document.getElementById('addMedicineForm').reset();
            loadInventoryData();
        }
    } catch (error) {
        console.error('Error saving medicine:', error);
    }
}

async function updateMedicine() {
    const medicineId = document.getElementById('editMedId').value;
    const medicineData = {
        Name: document.getElementById('editMedName').value,
        GenericName: document.getElementById('editMedGeneric').value,
        Brand: document.getElementById('editMedBrand').value,
        Category: document.getElementById('editMedCategory').value,
        DosageForm: document.getElementById('editMedDosage').value,
        Strength: document.getElementById('editMedStrength').value,
        Price: parseFloat(document.getElementById('editMedPrice').value) || 0,
        Manufacturer: document.getElementById('editMedManufacturer').value,
        Description: document.getElementById('editMedDescription').value
    };
    
    try {
        const result = await apiCall(`/medicines/${medicineId}`, {
            method: 'PUT',
            body: JSON.stringify(medicineData)
        });
        
        if (result) {
            showAlert('Medicine updated successfully!', 'success');
            bootstrap.Modal.getInstance(document.getElementById('editMedicineModal')).hide();
            loadInventoryData();
        }
    } catch (error) {
        console.error('Error updating medicine:', error);
    }
}

async function deleteMedicine(medicineId) {
    if (!confirm('Are you sure you want to delete this medicine?')) {
        return;
    }
    
    try {
        const result = await apiCall(`/medicines/${medicineId}`, {
            method: 'DELETE'
        });
        
        if (result) {
            showAlert('Medicine deleted successfully!', 'success');
            loadInventoryData();
        }
    } catch (error) {
        console.error('Error deleting medicine:', error);
    }
}

function editMedicine(medicineId) {
    const medicine = medicines.find(m => m.MedicineID === medicineId);
    if (medicine) {
        showEditMedicineModal(medicine);
    }
}

async function restockMedicine(stockId) {
    const quantity = prompt('Enter quantity to add:');
    if (!quantity || isNaN(quantity) || quantity <= 0) {
        showAlert('Please enter a valid quantity', 'warning');
        return;
    }
    
    try {
        const stockItem = stock.find(s => s.StockID === stockId);
        if (stockItem) {
            const result = await apiCall(`/stock/${stockId}`, {
                method: 'PUT',
                body: JSON.stringify({
                    QuantityAvailable: stockItem.QuantityAvailable + parseInt(quantity)
                })
            });
            
            if (result) {
                showAlert('Stock updated successfully!', 'success');
                loadInventoryData();
            }
        }
    } catch (error) {
        console.error('Error updating stock:', error);
    }
}

// Billing Functions
async function loadBillingData() {
    try {
        const medicinesData = await apiCall('/medicines');
        if (medicinesData) {
            medicines = medicinesData;
            populateMedicineSelect();
        }
    } catch (error) {
        console.error('Error loading billing data:', error);
    }
}

function populateMedicineSelect() {
    const select = document.getElementById('medicineSelect');
    select.innerHTML = '<option value="">Choose medicine...</option>';
    
    medicines.forEach(medicine => {
        const option = document.createElement('option');
        option.value = medicine.MedicineID;
        option.textContent = `${medicine.Name} - ₹${medicine.Price.toFixed(2)}`;
        select.appendChild(option);
    });
}

function addToBill() {
    const medicineId = parseInt(document.getElementById('medicineSelect').value);
    const quantity = parseInt(document.getElementById('quantity').value);
    
    if (!medicineId || !quantity || quantity <= 0) {
        showAlert('Please select a medicine and enter a valid quantity', 'warning');
        return;
    }
    
    const medicine = medicines.find(m => m.MedicineID === medicineId);
    if (!medicine) {
        showAlert('Medicine not found', 'danger');
        return;
    }
    
    // Check if medicine already in bill
    const existingItem = billItems.find(item => item.MedicineID === medicineId);
    if (existingItem) {
        existingItem.Quantity += quantity;
    } else {
        billItems.push({
            MedicineID: medicineId,
            Name: medicine.Name,
            Quantity: quantity,
            UnitPrice: medicine.Price,
            TotalPrice: medicine.Price * quantity
        });
    }
    
    updateBillDisplay();
    updateBillSummary();
    
    // Reset form
    document.getElementById('medicineSelect').value = '';
    document.getElementById('quantity').value = '1';
}

function updateBillDisplay() {
    const tbody = document.getElementById('billItems');
    tbody.innerHTML = '';
    
    billItems.forEach((item, index) => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${item.Name}</td>
            <td>${item.Quantity}</td>
            <td>₹${item.UnitPrice.toFixed(2)}</td>
            <td>₹${item.TotalPrice.toFixed(2)}</td>
            <td>
                <button class="btn btn-sm btn-danger" onclick="removeFromBill(${index})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function updateBillSummary() {
    const subtotal = billItems.reduce((sum, item) => sum + item.TotalPrice, 0);
    const tax = subtotal * 0.05; // 5% tax
    const total = subtotal + tax;
    
    document.getElementById('subtotal').textContent = `₹${subtotal.toFixed(2)}`;
    document.getElementById('tax').textContent = `₹${tax.toFixed(2)}`;
    document.getElementById('total').textContent = `₹${total.toFixed(2)}`;
}

function removeFromBill(index) {
    billItems.splice(index, 1);
    updateBillDisplay();
    updateBillSummary();
}

function clearBill() {
    billItems = [];
    updateBillDisplay();
    updateBillSummary();
}

async function processSale() {
    if (billItems.length === 0) {
        showAlert('Please add items to the bill', 'warning');
        return;
    }
    
    const paymentMethod = document.getElementById('paymentMethod').value;
    
    try {
        const saleData = {
            items: billItems.map(item => ({
                MedicineID: item.MedicineID,
                StockID: 1, // Placeholder - in real app, you'd select specific stock
                Quantity: item.Quantity,
                UnitPrice: item.UnitPrice
            })),
            payment_method: paymentMethod
        };
        
        const result = await apiCall('/sales', {
            method: 'POST',
            body: JSON.stringify(saleData)
        });
        
        if (result) {
            showAlert(`Sale processed successfully! Invoice: ${result.InvoiceNumber}`, 'success');
            clearBill();
            loadDashboardData(); // Refresh dashboard
        }
    } catch (error) {
        console.error('Error processing sale:', error);
    }
}

// Analytics Functions - This function is now defined later in the file

function createCategoryChart(data) {
    const ctx = document.getElementById('categoryChart').getContext('2d');
    
    // Process data by category
    const categoryData = {};
    data.forEach(item => {
        if (!categoryData[item.Category]) {
            categoryData[item.Category] = 0;
        }
        categoryData[item.Category] += item.TotalQuantity;
    });
    
    const labels = Object.keys(categoryData);
    const values = Object.values(categoryData);
    const colors = labels.map((_, index) => `hsl(${index * 360 / labels.length}, 70%, 50%)`);
    
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: colors,
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Sales Distribution by Category'
                },
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

function generateSeasonalRecommendations(data) {
    const container = document.getElementById('seasonalRecommendations');
    container.innerHTML = '';
    
    if (!data || data.length === 0) {
        container.innerHTML = `
            <div class="text-center p-4">
                <i class="fas fa-chart-line fa-3x text-muted mb-3"></i>
                <h5 class="text-muted">No Seasonal Data Available</h5>
                <p class="text-muted">Upload CSV data using the "Upload Sales Data for Seasonal Analysis" section above to see seasonal recommendations and analytics.</p>
            </div>
        `;
        return;
    }
    
    // Analyze seasonal patterns
    const seasonalPatterns = {};
    const medicineStats = {};
    
    data.forEach(item => {
        const medicine = item.MedicineName;
        const month = parseInt(item.Month);
        const quantity = parseInt(item.TotalQuantity) || 0;
        const season = item.Season;
        
        if (!seasonalPatterns[season]) {
            seasonalPatterns[season] = {};
        }
        if (!seasonalPatterns[season][medicine]) {
            seasonalPatterns[season][medicine] = 0;
        }
        seasonalPatterns[season][medicine] += quantity;
        
        if (!medicineStats[medicine]) {
            medicineStats[medicine] = { total: 0, seasons: {} };
        }
        medicineStats[medicine].total += quantity;
        medicineStats[medicine].seasons[season] = (medicineStats[medicine].seasons[season] || 0) + quantity;
    });
    
    // Generate recommendations based on actual data
    const recommendations = [];
    
    // Find top medicines for each season
    Object.keys(seasonalPatterns).forEach(season => {
        const seasonMedicines = seasonalPatterns[season];
        const sortedMedicines = Object.entries(seasonMedicines)
            .sort(([,a], [,b]) => b - a)
            .slice(0, 3) // Top 3 medicines per season
            .map(([medicine]) => medicine);
        
        if (sortedMedicines.length > 0) {
            const totalSales = Object.values(seasonMedicines).reduce((sum, qty) => sum + qty, 0);
            recommendations.push({
                title: `${season} Season`,
                medicines: sortedMedicines,
                reason: `Based on historical data, these medicines show highest sales (${totalSales} units total) during ${season.toLowerCase()} season.`,
                totalSales: totalSales
            });
        }
    });
    
    // Sort recommendations by total sales
    recommendations.sort((a, b) => b.totalSales - a.totalSales);
    
    if (recommendations.length === 0) {
        container.innerHTML = '<p class="text-muted">Insufficient data to generate seasonal recommendations.</p>';
        return;
    }
    
    // Display recommendations
    recommendations.forEach(rec => {
        const recDiv = document.createElement('div');
        recDiv.className = 'seasonal-recommendation mb-3 p-3 border rounded';
        recDiv.innerHTML = `
            <h6 class="text-primary"><i class="fas fa-leaf me-2"></i>${rec.title}</h6>
            <p><strong>Recommended Medicines:</strong> ${rec.medicines.join(', ')}</p>
            <p class="text-muted mb-0">${rec.reason}</p>
        `;
        container.appendChild(recDiv);
    });
}

// Load seasonal recommendations
async function loadSeasonalRecommendations() {
    try {
        const seasonalData = await apiCall('/analytics/seasonal');
        generateSeasonalRecommendations(seasonalData);
    } catch (error) {
        console.error('Error loading seasonal recommendations:', error);
        const container = document.getElementById('seasonalRecommendations');
        container.innerHTML = '<p class="text-danger">Failed to load seasonal recommendations. Please try again.</p>';
    }
}

// CSV Upload Functions
function handleCSVUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    // Validate file type
    if (!file.name.toLowerCase().endsWith('.csv')) {
        showAlert('Please select a CSV file.', 'warning');
        return;
    }
    
    const reader = new FileReader();
    reader.onload = function(e) {
        const csv = e.target.result;
        parseCSVData(csv);
    };
    reader.readAsText(file);
    
    // Clear the input so the same file can be selected again
    event.target.value = '';
}

function parseCSVData(csv) {
    const lines = csv.split('\n');
    const headers = lines[0].split(',');
    const data = [];
    
    for (let i = 1; i < lines.length; i++) {
        if (lines[i].trim()) {
            const values = lines[i].split(',');
            const row = {};
            headers.forEach((header, index) => {
                row[header.trim()] = values[index] ? values[index].trim() : '';
            });
            data.push(row);
        }
    }
    
    // Upload CSV data to backend with progress
    uploadCSVDataToBackend(data);
}

async function uploadCSVDataToBackend(data) {
    try {
        // Get progress elements from the upload section
        const progressBar = document.getElementById('uploadProgress');
        const statusText = document.getElementById('uploadStatus');
        
        if (progressBar && statusText) {
            // Update progress
            progressBar.style.width = '25%';
            statusText.textContent = 'Validating data format...';
            await new Promise(resolve => setTimeout(resolve, 500));
            
            progressBar.style.width = '50%';
            statusText.textContent = 'Uploading to server...';
            await new Promise(resolve => setTimeout(resolve, 500));
            
            // Upload to backend
            const response = await apiCall('/analytics/upload-csv', {
                method: 'POST',
                body: JSON.stringify({ data: data })
            });
            
            progressBar.style.width = '75%';
            statusText.textContent = 'Processing on server...';
            await new Promise(resolve => setTimeout(resolve, 500));
            
            progressBar.style.width = '100%';
            statusText.textContent = 'Complete!';
            await new Promise(resolve => setTimeout(resolve, 300));
            
            // Show success message
            showAlert(`CSV data uploaded successfully! ${response.records_processed} records processed. Go to Analytics & Reports to view seasonal recommendations.`, 'success');
            
            // Restore upload section
            restoreUploadSection();
            
            // Reload data based on current page
            const currentPage = document.querySelector('.page:not(.d-none)');
            if (currentPage && currentPage.id === 'analyticsPage') {
                // If on analytics page, reload analytics
                await loadAnalyticsData();
            } else {
                // If on dashboard, reload dashboard data
                await loadDashboardData();
            }
            
        } else {
            // Fallback if progress elements not found
            const response = await apiCall('/analytics/upload-csv', {
                method: 'POST',
                body: JSON.stringify({ data: data })
            });
            
            showAlert(`CSV data uploaded successfully! ${response.records_processed} records processed. Go to Analytics & Reports to view seasonal recommendations.`, 'success');
            restoreUploadSection();
            
            // Reload data based on current page
            const currentPage = document.querySelector('.page:not(.d-none)');
            if (currentPage && currentPage.id === 'analyticsPage') {
                // If on analytics page, reload analytics
                await loadAnalyticsData();
            } else {
                // If on dashboard, reload dashboard data
                await loadDashboardData();
            }
        }
        
    } catch (error) {
        console.error('Error uploading CSV data:', error);
        
        // Show error in upload section
        const uploadSection = document.querySelector('.card-body');
        uploadSection.innerHTML = `
            <div class="text-center p-4">
                <i class="fas fa-exclamation-triangle fa-3x text-danger mb-3"></i>
                <h5 class="text-danger">Upload Failed</h5>
                <p class="text-muted">Error: ${error.message || 'Unknown error occurred'}</p>
                <button class="btn btn-primary" onclick="restoreUploadSection()">
                    <i class="fas fa-upload me-2"></i>Try Again
                </button>
            </div>
        `;
        showAlert('Failed to upload CSV data. Please try again.', 'danger');
    }
}

function processSeasonalData(data) {
    // Update seasonal chart with new data
    const monthlyData = {};
    
    data.forEach(row => {
        const month = parseInt(row.Month);
        const medicine = row.MedicineName;
        const quantity = parseInt(row.Quantity);
        
        if (!monthlyData[medicine]) {
            monthlyData[medicine] = new Array(12).fill(0);
        }
        monthlyData[medicine][month - 1] += quantity;
    });
    
    // Update the seasonal chart
    updateSeasonalChart(monthlyData);
}

function updateSeasonalChart(data) {
    const ctx = document.getElementById('seasonalChart').getContext('2d');
    
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const datasets = Object.keys(data).slice(0, 5).map((medicine, index) => ({
        label: medicine,
        data: data[medicine],
        borderColor: `hsl(${index * 72}, 70%, 50%)`,
        backgroundColor: `hsla(${index * 72}, 70%, 50%, 0.1)`,
        tension: 0.4
    }));
    
    // Destroy existing chart if it exists
    if (window.seasonalChart) {
        window.seasonalChart.destroy();
    }
    
    window.seasonalChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: months,
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Monthly Sales by Medicine (From CSV Data)'
                },
                legend: {
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Quantity Sold'
                    }
                }
            }
        }
    });
}

function uploadCSV() {
    const fileInput = document.getElementById('csvFile');
    if (fileInput.files.length === 0) {
        showAlert('Please select a CSV file first', 'warning');
        return;
    }
    
    const file = fileInput.files[0];
    
    // Validate file type
    if (!file.name.toLowerCase().endsWith('.csv')) {
        showAlert('Please select a CSV file.', 'warning');
        return;
    }
    
    // Show loading in the upload section
    showUploadProgress();
    
    const reader = new FileReader();
    reader.onload = function(e) {
        const csv = e.target.result;
        parseCSVData(csv);
    };
    reader.readAsText(file);
    
    // Clear the input so the same file can be selected again
    fileInput.value = '';
}

function showUploadProgress() {
    const uploadSection = document.querySelector('.card-body');
    const originalContent = uploadSection.innerHTML;
    
    // Store original content for restoration
    uploadSection.dataset.originalContent = originalContent;
    
    uploadSection.innerHTML = `
        <div class="text-center p-4">
            <div class="spinner-border text-primary mb-3" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <h5>Uploading CSV Data...</h5>
            <p class="text-muted">Processing your sales data</p>
            <div class="progress mb-3">
                <div class="progress-bar progress-bar-striped progress-bar-animated" 
                     role="progressbar" style="width: 0%" id="uploadProgress"></div>
            </div>
            <p class="text-muted" id="uploadStatus">Preparing data...</p>
        </div>
    `;
}

function restoreUploadSection() {
    const uploadSection = document.querySelector('.card-body');
    const originalContent = uploadSection.dataset.originalContent;
    if (originalContent) {
        uploadSection.innerHTML = originalContent;
        delete uploadSection.dataset.originalContent;
    }
}

function downloadSampleCSV() {
    const link = document.createElement('a');
    link.href = 'sample_sales_data.csv';
    link.download = 'sample_sales_data.csv';
    link.click();
}

// Utility Functions
function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at the top of the current page
    const currentPage = document.querySelector('.page:not(.d-none)');
    currentPage.insertBefore(alertDiv, currentPage.firstChild);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

// Load comprehensive analytics data
async function loadAnalyticsData() {
    try {
        const analytics = await apiCall('/analytics/reports');
        
        // Load category chart
        createCategoryChart(analytics.category_performance);
        
        // Load monthly trend chart
        createMonthlyTrendChart(analytics.monthly_trend);
        
        // Load top medicines
        loadTopMedicines(analytics.top_medicines);
        
        // Load low stock alert
        loadLowStockAlert(analytics.low_stock);
        
        // Load seasonal recommendations (only if CSV data exists)
        loadSeasonalRecommendations();
        
    } catch (error) {
        console.error('Error loading analytics data:', error);
        showAlert('Failed to load analytics data. Please try again.', 'danger');
    }
}

// Create category performance chart
function createCategoryChart(categoryData) {
    const ctx = document.getElementById('categoryChart').getContext('2d');
    
    if (window.categoryChartInstance) {
        window.categoryChartInstance.destroy();
    }
    
    if (!categoryData || categoryData.length === 0) {
        ctx.fillText('No category data available', 10, 50);
        return;
    }
    
    const labels = categoryData.map(item => item.Category);
    const data = categoryData.map(item => parseFloat(item.TotalRevenue) || 0);
    const colors = labels.map((_, index) => `hsl(${index * 360 / labels.length}, 70%, 50%)`);
    
    window.categoryChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors,
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// Create monthly trend chart
function createMonthlyTrendChart(trendData) {
    const ctx = document.getElementById('monthlyTrendChart').getContext('2d');
    
    if (window.monthlyTrendChartInstance) {
        window.monthlyTrendChartInstance.destroy();
    }
    
    if (!trendData || trendData.length === 0) {
        ctx.fillText('No trend data available', 10, 50);
        return;
    }
    
    const labels = trendData.map(item => item.Month);
    const revenueData = trendData.map(item => parseFloat(item.TotalRevenue) || 0);
    const quantityData = trendData.map(item => parseInt(item.TotalQuantity) || 0);
    
    window.monthlyTrendChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Revenue (₹)',
                data: revenueData,
                borderColor: 'rgb(75, 192, 192)',
                backgroundColor: 'rgba(75, 192, 192, 0.2)',
                yAxisID: 'y'
            }, {
                label: 'Quantity Sold',
                data: quantityData,
                borderColor: 'rgb(255, 99, 132)',
                backgroundColor: 'rgba(255, 99, 132, 0.2)',
                yAxisID: 'y1'
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Revenue (₹)'
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Quantity'
                    },
                    grid: {
                        drawOnChartArea: false,
                    },
                }
            }
        }
    });
}

// Load top selling medicines
function loadTopMedicines(topMedicines) {
    const container = document.getElementById('topMedicines');
    container.innerHTML = '';
    
    if (!topMedicines || topMedicines.length === 0) {
        container.innerHTML = '<p class="text-muted">No sales data available</p>';
        return;
    }
    
    topMedicines.forEach((medicine, index) => {
        const medicineDiv = document.createElement('div');
        medicineDiv.className = 'd-flex justify-content-between align-items-center mb-2 p-2 border rounded';
        medicineDiv.innerHTML = `
            <div>
                <strong>${index + 1}. ${medicine.MedicineName}</strong>
                <br><small class="text-muted">${medicine.Category}</small>
            </div>
            <div class="text-end">
                <div class="fw-bold">₹${parseFloat(medicine.TotalRevenue).toFixed(2)}</div>
                <small class="text-muted">${medicine.TotalQuantity} units</small>
            </div>
        `;
        container.appendChild(medicineDiv);
    });
}

// Load low stock alert
function loadLowStockAlert(lowStock) {
    const container = document.getElementById('lowStockAlert');
    container.innerHTML = '';
    
    if (!lowStock || lowStock.length === 0) {
        container.innerHTML = '<p class="text-success"><i class="fas fa-check-circle me-2"></i>All medicines are well stocked</p>';
        return;
    }
    
    lowStock.forEach(medicine => {
        const alertDiv = document.createElement('div');
        alertDiv.className = 'alert alert-warning mb-2';
        alertDiv.innerHTML = `
            <div class="d-flex justify-content-between align-items-center">
                <div>
                    <strong>${medicine.MedicineName}</strong>
                    <br><small>${medicine.Category}</small>
                </div>
                <div class="text-end">
                    <span class="badge bg-danger">${medicine.QuantityAvailable} left</span>
                    <br><small>Reorder at: ${medicine.ReorderLevel}</small>
                </div>
            </div>
        `;
        container.appendChild(alertDiv);
    });
}

// Initialize charts when page loads
document.addEventListener('DOMContentLoaded', function() {
    // Set up chart containers
    const chartContainers = document.querySelectorAll('canvas');
    chartContainers.forEach(canvas => {
        canvas.style.maxHeight = '400px';
    });
});
