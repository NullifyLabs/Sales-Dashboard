# A dictionary holding the "recipes" for each supplier.
SUPPLIER_CONFIGS = {
    'scoop': {
        'source_type': 'xml_api',
        'url': 'https://scoop.co.za/scoop_pricelist.xml',
        'data_path': './/entry',  # This is an XPath to find all 'product' elements
        'auth': {'type': 'none'},
        'field_mapping': {
            'supplier_name': "Scoop",
            'sku': 'SKU',
            'name': 'Description',
            'description': 'Description',
            'cost_price': 'DealerPrice',
            'cpt_stock_quantity': 'CPT',
            'jhb_stock_quantity': 'JHB',
            'image_url': "ImageURL",
            'brand': 'Manufacturer',
        }
    },
    'mustek': {
        'source_type': 'csv_url',
        'url': 'https://api.mustek.co.za/Customer/ItemsStock.ashx?CustomerToken=6e711112-3ac7-48e3-95ec-a5b5d181ae9f',
        'auth': {'type': 'none'},
        'field_mapping': {
            'supplier_name': "Mustek",
            # Create a unique SKU from the order and product name
            'sku': "ItemId",
            'name': 'Description',
            'description': "Description",
            'cost_price': 'Price',
            'cpt_stock_quantity': 'QtyAvailable',
            'image_url': 'Primary Image',
            'brand': 'ProductLine',
        }
    },
    'syntech': {
        'source_type': 'xml_api',
        'url': 'https://www.syntech.co.za/feeds/feedhandler.php?key=2880A30C-9523-4E6F-A37C-B7CB8546D85F&feed=syntech-xml-full',
        'data_path': './/product',
        'auth': {'type': 'none'},
        'field_mapping': {
            'supplier_name': "Syntech",
            # Create a unique SKU from the order and product name
            'sku': "sku",
            'name': 'name',
            'description': "description",
            'cost_price': 'price',
            'cpt_stock_quantity': 'cptstock',
            'jhb_stock_quantity': 'jhbstock',
            'image_url': 'featured_image',
            'brand': 'attributes/brand',
            'promotion': 'promo_price',
            'color': 'attributes/colour',
            'size': 'attributes/size',
            'warranty': 'attributes/warranty',
            'category': 'categories',
        }
    },
    'frontosa': {
        'source_type': 'json_api',
        'url': 'http://live.frontosacpt.co.za/json/stock.asp?token=181057ABrv6VXUw',
        'data_path': 'items',
        'auth': {'type': 'none'},
        'field_mapping': {
            'supplier_name': "Frontosa",
            # Create a unique SKU from the order and product name
            'sku': "code",
            'name': 'desc',
            'description': "desc",
            'cost_price': 'price',
            'cpt_stock_quantity': 'qty_cpt',
            'jhb_stock_quantity': 'qty_jhb',
        }
    },
    'asbis': {
        'source_type': 'xml_api',
        'url': 'https://services.it4profit.com/product/en/739/PriceAvail.xml',
        'data_path': './/PRICE',
        'auth': {
            'type': 'url_params',
            'username_param': 'USERNAME',
            'password_param': 'PASSWORD',
            'username_env_var': 'ASBIS_USERNAME',
            'password_env_var': 'ASBIS_PASSWORD',
        },
        'field_mapping': {
            'supplier_name': "ASBIS",
            'sku': "WIC",
            'name': 'DESCRIPTION',
            'description': "DESCRIPTION",
            'cost_price': 'MY_PRICE',
            'cpt_stock_quantity': lambda item: int((item.findtext('AVAIL', default='0') or '0').rstrip('+').strip()),
            'brand': 'VENDOR_NAME',
            'warranty': lambda item: (item.findtext('WARRANTYTERM', default='0') or '0')+' Months',
            'category': 'GROUP_NAME',
            'image_url': 'SMALL_IMAGE',
        }
    },
    'tarsus': {
        'source_type': 'json_api',
        'url': 'https://feedgen.tarsusonline.co.za/api/DataFeed/Customer-ProductCatalogue',
        'data_path': 'Products',
        'auth': {
            'type': 'bearer_token',
            'token_env_var': 'TARSUS_BEARER_TOKEN'
        },
        'field_mapping': {
            'supplier_name': "Tarsus",
            'sku': "Product_Number",
            'name': 'Short_Advertising_Description',
            'description': "Product_Description",
            'cost_price': 'Price_ex_Vat',
            'cpt_stock_quantity': 'Available_Stock',
            'brand': 'Manufacturer',
            'category': 'Category',
            'image_url': 'Image_URL',
        }
    },
    'axiz': {
        'source_type': 'json_api',
        'url': 'https://api.goaxiz.co.za/api/services/app/PriceList/SearchPriceList',
        'data_path': 'result',
        'pagination': {
            'type': 'page_number',
            'param': 'pageIndex',
        },
        'method': 'POST',
        'post_data': {
                    "filter": "",
                    "advancedFilter": {
                        "ProductCategory": ""
                    },
                    "maxResultCount": 1000,
                    "market": 14,
                    "brandFilter" : ["HPIC", "Dell","Lenovo"],
                    "productCodeFilter": []
                    },
        'auth': {
            'type': 'oauth2_client_credentials',
            'token_url': 'https://identity.goaxiz.co.za/connect/token',
            'client_id_env_var': 'AXIZ_CLIENT_ID',
            'client_secret_env_var': 'AXIZ_CLIENT_SECRET',
        },
        'field_mapping': {
            'supplier_name': "Axiz",
            'sku': 'itemId',
            'name': 'productDescription',
            'description': 'productDescription',
            'cost_price': 'price',
            'cpt_stock_quantity': 'onHand',
            'brand': 'brand.brandName',
            'category': 'productCategory',
            'image_url': 'defaultImageUrl',
        }
    },
    'pinnacle': {
        'source_type': 'xml_api',
        'url': 'https://www.pinnacle.co.za/pinnacle/productfeed/xml/id/8832/uid/8940fa28-4c38-4a8c-b875-fb43f3969492/',
        'data_path': './/PTH_XaltPL_Feed_SPCTUNI016',
        'auth': {'type': 'none'},
        'field_mapping': {
            'supplier_name': "Pinnacle",
            # Create a unique SKU from the order and product name
            'sku': "StockCode",
            'name': 'ProdName',
            'description': "ProdName",
            'cost_price': 'ProdPriceExclVAT',
            'cpt_stock_quantity': 'ProdQty',
            'image_url': 'ProdImg',
            'brand': 'Brand',
            'category': 'TopCat',
        }
    },
}