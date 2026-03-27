// src/components/CategoryTree.jsx
import React, { useState } from 'react';

const CategoryNode = ({ node, onCategoryChange, selectedCategories }) => {
    const [isExpanded, setIsExpanded] = useState(false);
    const hasChildren = node.children && node.children.length > 0;
    
    // The selection is now based on the node's ID
    const isChecked = selectedCategories.includes(node.id);

    return (
        <li>
            <div className="checkbox-item">
                {hasChildren && (
                    <button 
                        className="expand-button" 
                        onClick={() => setIsExpanded(!isExpanded)}
                    >
                        {isExpanded ? '−' : '+'}
                    </button>
                )}
                <input
                    type="checkbox"
                    id={`category-${node.id}`}
                    checked={isChecked}
                    // Pass the node's ID to the handler
                    onChange={() => onCategoryChange(node.id)}
                />
                <label htmlFor={`category-${node.id}`}>{node.name}</label>
            </div>
            {isExpanded && hasChildren && (
                // Recursive call for the children
                <CategoryTree
                    nodes={node.children}
                    onCategoryChange={onCategoryChange}
                    selectedCategories={selectedCategories}
                />
            )}
        </li>
    );
};

const CategoryTree = ({ nodes, onCategoryChange, selectedCategories }) => {
    return (
        <ul className="category-tree">
            {nodes.map(node => (
                <CategoryNode
                    key={node.id}
                    node={node}
                    onCategoryChange={onCategoryChange}
                    selectedCategories={selectedCategories}
                />
            ))}
        </ul>
    );
};

export default CategoryTree;