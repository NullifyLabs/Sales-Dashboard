// src/App.jsx
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import ProductTable from './components/ProductTable';
import CategoryTree from './components/CategoryTree';
import Login from './components/Login';
import './App.css';

function App() {
    const [token, setToken] = useState(null);
    const [inputValue, setInputValue] = useState('');
    const [submittedSearchTerm, setSubmittedSearchTerm] = useState('');
    const [submittedMinPrice, setSubmittedMinPrice] = useState('');
    const [submittedMaxPrice, setSubmittedMaxPrice] = useState('');
    const [categorySearchTerm, setCategorySearchTerm] = useState('');
    const [categoryTree, setCategoryTree] = useState([]);

    const [suppliers, setSuppliers] = useState([]);
    const [availableBrands, setAvailableBrands] = useState([]);
    const [supplierFilter, setSupplierFilter] = useState('');
    const [brandFilter, setBrandFilter] = useState([]);
    const [categoryFilter, setCategoryFilter] = useState([]);
    const [availableCategories, setAvailableCategories] = useState([]);
    const [minPrice, setMinPrice] = useState('');
    const [maxPrice, setMaxPrice] = useState('');
    

    const [isSidebarOpen, setIsSidebarOpen] = useState(false);
    const [currentPage, setCurrentPage] = useState(1);
    const [pageSize, setPageSize] = useState(25);

    // Check if a token is saved in local storage when the app loads
    useEffect(() => {
        const storedToken = localStorage.getItem('authToken');
        if (storedToken) {
            setToken(storedToken);
        }
    }, []);

    useEffect(() => {
        const fetchSuppliers = async () => {
            if (token) {
                try {
                    const response = await axios.get('http://127.0.0.1:8000/api/suppliers/', {
                        headers: { Authorization: `Token ${token}` }
                    });
                    setSuppliers(response.data.results);
                } catch (error) {
                    console.error("Failed to fetch suppliers", error);
                }
            }
        };
        fetchSuppliers();
    }, [token]);

    useEffect(() => {
        const fetchFacets = async () => {
            if (token) {
                try {
                    const params = {
                        search: submittedSearchTerm,
                        supplier_name: supplierFilter,
                        brand__in: brandFilter.join(','),
                        category: categoryFilter.join(','),
                        min_price: submittedMinPrice,
                        max_price: submittedMaxPrice,
                    };
                    const response = await axios.get('http://127.0.0.1:8000/api/products/facets/', {
                        headers: { Authorization: `Token ${token}` },
                        params: params
                    });
                    setSuppliers(response.data.suppliers);
                    setAvailableBrands(response.data.brands);
                    setCategoryTree(response.data.categories);

                    if (brandFilter.length > 0 && !brandFilter.every(b => availableBrands.includes(b))) {
                        setBrandFilter([]);
                    }

                } catch (error) {
                    console.error("Failed to fetch facets", error);
                }
            }
        };
        fetchFacets();
    }, [token, submittedSearchTerm, supplierFilter, brandFilter, submittedMinPrice, submittedMaxPrice]);

    useEffect(() => {
        setCurrentPage(1);
    }, [submittedSearchTerm, supplierFilter, brandFilter, categoryFilter, submittedMinPrice, submittedMaxPrice, pageSize]);

    const handleLogout = () => {
        setToken(null);
        localStorage.removeItem('authToken');
    };

    const handleSearchSubmit = (e) => {
        // Prevent the browser from reloading the page
        e.preventDefault(); 
        setSubmittedSearchTerm(inputValue);
        //setCurrentPage(1);
    };

    const handleFilterApply = () => {
        // This sets the submitted values for the advanced filters
        setSubmittedMinPrice(minPrice);
        setSubmittedMaxPrice(maxPrice);
    };

    const handleClearFilters = () => {
        // Clear the input fields
        setInputValue('');
        setSupplierFilter('');
        setBrandFilter([]);
        setCategoryFilter([]);
        setMinPrice('');
        setMaxPrice('');
        // Clear the submitted values to trigger a fresh search
        setSubmittedSearchTerm('');
        setSubmittedMinPrice('');
        setSubmittedMaxPrice('');
        setCurrentPage(1);
    };

    const handleBrandChange = (brandName) => {
        setBrandFilter(prev => 
            prev.includes(brandName)
                ? prev.filter(b => b !== brandName) // Uncheck: remove from array
                : [...prev, brandName] // Check: add to array
        );
    };
    const handleCategoryChange = (categoryId) => {
        setCategoryFilter(prev => 
            prev.includes(categoryId)
                ? prev.filter(id => id !== categoryId)
                : [...prev, categoryId]
        );
    };

    return (
    <div className="app-container">
        {!token ? (
            <Login setToken={setToken} />
        ) : (
            // This is our new main layout container
            <div className="dashboard-layout">
                <div className={`filter-sidebar ${isSidebarOpen ? 'open' : ''}`}>
                    <button className="close-sidebar-button" onClick={() => setIsSidebarOpen(false)}>×</button>
                    <h2>Filters</h2>
                    <div className="filter-group">
                        <label>Supplier</label>
                        <select value={supplierFilter} onChange={(e) => setSupplierFilter(e.target.value)}>
                            <option value="">All Suppliers</option>
                            {suppliers.map((supplier, index) => {
                                // This will log every single item in the array to see its structure
                                console.log(`Item at index ${index}:`, supplier);

                                // Create a robust key that tries id, then name, then falls back to the index
                                const key = supplier.id || supplier.name || index;
                                // Handle cases where the item might be an object or a string
                                const name = supplier.name || supplier;

                                return (
                                    <option key={key} value={name}>
                                        {name}
                                    </option>
                                );
                            })}
                        </select>
                    </div>
                    <div className="filter-group">
                        <label>Brand</label>
                        <div className="checkbox-list">
                            {availableBrands.map(brand => (
                                <div key={brand} className="checkbox-item">
                                    <input
                                        type="checkbox"
                                        id={`brand-${brand}`}
                                        checked={brandFilter.includes(brand)}
                                        onChange={() => handleBrandChange(brand)}
                                    />
                                    <label htmlFor={`brand-${brand}`}>{brand}</label>
                                </div>
                            ))}
                        </div>
                    </div>
                    <div className="filter-group">
                        <label>Category</label>
                        <div className="checkbox-list">
                            <CategoryTree
                                nodes={categoryTree} // Pass the tree from the API
                                onCategoryChange={handleCategoryChange}
                                selectedCategories={categoryFilter} // Pass the array of selected IDs
                            />
                        </div>
                    </div>
                    <div className="filter-group">
                        <label>Price Range</label>
                        <input 
                            type="number" 
                            placeholder="Min Price" 
                            value={minPrice}
                            onChange={(e) => setMinPrice(e.target.value)}
                        />
                        <input 
                            type="number" 
                            placeholder="Max Price" 
                            value={maxPrice}
                            onChange={(e) => setMaxPrice(e.target.value)}
                        />
                    </div>
                    <div className="filter-actions">
                        <button onClick={handleFilterApply} className="apply-filters-button">Apply Filters</button>
                        <button onClick={handleClearFilters} className="clear-button">Clear All</button>
                    </div>
                </div>

                <div className="main-content">
                    <nav className="top-navbar">
                        <div className="navbar-left">
                            <button className="mobile-filter-toggle" onClick={() => setIsSidebarOpen(true)}>
                                ☰ Filters
                            </button>
                        </div>
                        <div className="navbar-center">
                            <h1>Sales Dashboard</h1>
                        </div>
                        <div className="navbar-right">
                            <button onClick={handleLogout} className="logout-button">Logout</button>
                        </div>
                    </nav>
                    <form onSubmit={handleSearchSubmit} className="search-form">
                        <input
                            type="text"
                            placeholder="Search by product, SKU..."
                            className="search-input"
                            value={inputValue}
                            onChange={(e) => setInputValue(e.target.value)}
                        />
                        <button type="submit" className="search-button">Search</button>
                    </form>
                    <ProductTable 
                        token={token} 
                        searchTerm={submittedSearchTerm}
                        supplierFilter={supplierFilter}
                        brandFilter={brandFilter}
                        categoryFilter={categoryFilter}
                        minPrice={submittedMinPrice}
                        maxPrice={submittedMaxPrice}
                        currentPage={currentPage}
                        setCurrentPage={setCurrentPage}
                        pageSize={pageSize}
                        setPageSize={setPageSize}
                    />
                </div>
            </div>
        )}
    </div>
);
}

export default App;