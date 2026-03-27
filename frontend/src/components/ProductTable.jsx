// src/components/ProductTable.jsx
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import ProductModal from './ProductModal';

const generatePageNumbers = (currentPage, totalPages) => {
    const pages = [];
    // Show the first page
    if (totalPages > 0) pages.push(1);

    // Show ellipsis and a window of pages around the current page
    if (currentPage > 3) {
        pages.push('...');
    }
    if (currentPage > 2) {
        pages.push(currentPage - 1);
    }
    if (currentPage !== 1 && currentPage !== totalPages) {
        pages.push(currentPage);
    }
    if (currentPage < totalPages - 1) {
        pages.push(currentPage + 1);
    }
    if (currentPage < totalPages - 2) {
        pages.push('...');
    }

    // Show the last page
    if (totalPages > 1) pages.push(totalPages);
    
    // Remove duplicates that can occur at the edges
    return [...new Set(pages)]; 
};

const ProductTable = ({ token, searchTerm, supplierFilter, minPrice, maxPrice, brandFilter, categoryFilter, currentPage, setCurrentPage, pageSize, setPageSize }) => {
    const [products, setProducts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [totalCount, setTotalCount] = useState(0);
    const [sortOrder, setSortOrder] = useState('-stock_quantity');
    const [selectedProduct, setSelectedProduct] = useState(null);

    useEffect(() => {
        const fetchProducts = async () => {
            if (!token) return; // Don't fetch if there's no token

            setLoading(true); // Set loading true on new fetch
            setError(null);

            // Prepare the query parameters
            const params = {
                search: searchTerm,
                page: currentPage,
                ordering: sortOrder,
                supplier_name: supplierFilter,
                min_price: minPrice,
                max_price: maxPrice,
                brand__in: brandFilter.join(','),
                category: categoryFilter.join(','),
                page_size: pageSize,
            };

            try {
                const response = await axios.get('http://127.0.0.1:8000/api/products/', {
                    headers: {
                        Authorization: `Token ${token}` // Add the token to the header
                    },
                    params: params
                });
                // The data is now in the 'results' field
                setProducts(response.data.results);
                // Set the total count from the API response
                setTotalCount(response.data.count);
            } catch (err) {
                setError('Failed to fetch products.');
                console.error(err);
            } finally {
                setLoading(false);
            }
        };

        fetchProducts();
    }, [token, searchTerm, currentPage, sortOrder, supplierFilter, minPrice, maxPrice, brandFilter, categoryFilter, pageSize]); // Re-run the effect if the token changes

    // Reset to page 1 whenever a new search is performed
    useEffect(() => {
        setCurrentPage(1);
    }, [searchTerm]);

    useEffect(() => {
        const searchForm = document.getElementById('page-top');
        if (searchForm) {
            searchForm.scrollIntoView({ behavior: 'smooth' });
        }
    }, [products]);

    // --- Handlers for Next/Previous buttons ---
    const handlePrevious = () => {
        if (currentPage > 1) {
            setCurrentPage(currentPage - 1);
        }
    };

    const handleNext = () => {
        // Check if there is a next page
        if ((currentPage * pageSize) < totalCount) {
            setCurrentPage(currentPage + 1);
        }
    };

    const handleSort = (field) => {
        const isAscending = sortOrder === field;
        // If already ascending, sort descending; otherwise, sort ascending.
        setSortOrder(isAscending ? `-${field}` : field);
    };

    // --- Helper to show a sort indicator arrow ---
    const getSortIndicator = (field) => {
        if (sortOrder === field) return ' ▲'; // Ascending
        if (sortOrder === `-${field}`) return ' ▼'; // Descending
        return null;
    };

    const handlePageClick = (page) => {
        if (typeof page === 'number') {
            setCurrentPage(page);
        }
    };

    if (loading) return <p>Loading products...</p>;
    if (error) return <p style={{ color: 'red' }}>{error}</p>;

    const totalPages = Math.ceil(totalCount / pageSize);
    const pageNumbers = generatePageNumbers(currentPage, totalPages);

    return (
        <div>
            <div className="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>SKU</th>
                            {/* Make headers clickable */}
                            <th className="sortable-header" onClick={() => handleSort('description')}>
                                Description{getSortIndicator('description')}
                            </th>
                            <th style={{ width: '15%' }} className="sortable-header" onClick={() => handleSort('brand')}>
                                Brand{getSortIndicator('brand')}
                            </th>
                            <th>Supplier</th>
                            <th className="sortable-header" onClick={() => handleSort('cost_price')}>
                                Cost Price{getSortIndicator('price')}
                            </th>
                            <th className="sortable-header" onClick={() => handleSort('cpt_stock_quantity')}>
                                CPT Stock{getSortIndicator('cpt_stock_quantity')}
                            </th>
                            <th className="sortable-header" onClick={() => handleSort('jhb_stock_quantity')}>
                                JHB Stock{getSortIndicator('jhb_stock_quantity')}
                            </th>
                        </tr>
                    </thead>
                    <tbody>
                        {products.length > 0 ? (
                            products.map((product) => (
                                <tr 
                                    key={product.id}
                                    className="clickable-row" 
                                    onClick={() => setSelectedProduct(product)}
                                >
                                    <td>{product.sku}</td>
                                    <td>{product.description}</td>
                                    <td>{product.brand}</td>
                                    <td>{product.supplier.name}</td>
                                    <td>R{parseFloat(product.cost_price).toFixed(2)}</td>
                                    <td>{product.cpt_stock_quantity}</td>
                                    <td>{product.jhb_stock_quantity}</td>
                                </tr>
                        ))
                    ) : (
                            <tr>
                                <td colSpan="5">No products found.</td>
                            </tr>
                        )}
                    </tbody>
                </table>
            </div>
            <div className="pagination-controls">

                <div className="page-size-selector">
                    <label htmlFor="pageSize">Items per page:</label>
                    <select 
                        id="pageSize"
                        value={pageSize} 
                        onChange={(e) => {
                            setPageSize(Number(e.target.value));
                            setCurrentPage(1); // Reset to page 1
                        }}
                    >
                        <option value={10}>10</option>
                        <option value={25}>25</option>
                        <option value={50}>50</option>
                        <option value={100}>100</option>
                    </select>
                </div>
    
                <button 
                    onClick={() => handlePageClick(currentPage - 1)} 
                    disabled={currentPage === 1}
                >
                    Previous
                </button>

                {pageNumbers.map((page, index) =>
                    typeof page === 'number' ? (
                        <button
                            key={index}
                            onClick={() => handlePageClick(page)}
                            className={`page-button ${currentPage === page ? 'active-page' : ''}`}
                        >
                            {page}
                        </button>
                    ) : (
                        <span key={index} className="ellipsis">...</span>
                    )
                )}

                <button 
                    onClick={() => handlePageClick(currentPage + 1)} 
                    disabled={currentPage === totalPages || totalPages === 0}
                >
                    Next
                </button>
            </div>
            {selectedProduct && (
                <ProductModal 
                    product={selectedProduct} 
                    onClose={() => setSelectedProduct(null)} 
                />
            )}
        </div>
        
    );
};

export default ProductTable;