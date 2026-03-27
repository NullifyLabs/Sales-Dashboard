import React from 'react';
import DOMPurify from 'dompurify';

const ProductModal = ({ product, onClose }) => {
    if (!product) return null;

    const cleanDescription = DOMPurify.sanitize(product.description);

    return (
        <div className="modal-overlay" onClick={onClose}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                <div className="modal-header">
                    <h2>
                        {product.name && product.name.split(' ').length > 10
                            ? product.name.split(' ').slice(0, 10).join(' ')
                            : product.name
                        }
                    </h2>
                    <button className="close-button" onClick={onClose}>×</button>
                </div>
                <div className="modal-body">
                    {product.image_url && (
                        <img src={product.image_url} alt={product.name} className="modal-image" />
                    )}
                    <div className="modal-details">
                        <p><strong>SKU:</strong> {product.sku}</p>
                        {product.brand && <p><strong>Brand:</strong> {product.brand}</p>}
                        {product.category && <p><strong>Category:</strong> {product.category.name}</p>}
                        <p><strong>Supplier:</strong> {product.supplier.name}</p>
                        <p><strong>Cost Price:</strong> R{parseFloat(product.cost_price).toFixed(2)}</p>
                        <p><strong>CPT Stock:</strong> {product.cpt_stock_quantity}</p>
                        <p><strong>JHB Stock:</strong> {product.jhb_stock_quantity}</p>
                        {product.color && <p><strong>Color:</strong> {product.color}</p>}
                        {product.size && <p><strong>Size:</strong> {product.size}</p>}
                        {product.warranty && <p><strong>Warranty:</strong> {product.warranty}</p>}
                        {product.promotion && (
                            <>
                                <hr />
                                <p><strong>Promotion Price:</strong> ${parseFloat(product.promotion).toFixed(2)}</p>
                                {product.promo_date && <p><strong>Promo Ends:</strong> {product.promo_date}</p>}
                            </>
                        )}
                        <div dangerouslySetInnerHTML={{ __html: cleanDescription }} />
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ProductModal;