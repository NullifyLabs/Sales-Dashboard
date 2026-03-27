# core/management/commands/import_products.py
import os
import io
import pandas as pd
import requests
from django.core.management.base import BaseCommand
from dotenv import load_dotenv
from lxml import etree
from core.models import Supplier, Product, Category
from core.importer_configs import SUPPLIER_CONFIGS

class Command(BaseCommand):
    help = 'Imports products from a specified supplier configuration.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--supplier',
            type=str,
            help='The name of the supplier to import from (must match a key in SUPPLIER_CONFIGS)',
            choices=SUPPLIER_CONFIGS.keys(), # Dynamically get choices from our config
            required=False
        )

    def handle(self, *args, **options):
        supplier_name = options['supplier']
        
        if supplier_name:
            # If a supplier is specified, run for only that one
            self.stdout.write(self.style.SUCCESS(f'Starting import for supplier: "{supplier_name}"'))
            config = SUPPLIER_CONFIGS[supplier_name]
            self.run_importer(supplier_name, config)
        else:
            # If no supplier is specified, run for all of them
            self.stdout.write(self.style.SUCCESS('Starting import for all configured suppliers...'))
            for name, config in SUPPLIER_CONFIGS.items():
                self.stdout.write(f'\n--- Importing from {name} ---')
                self.run_importer(name, config)
                
        self.stdout.write(self.style.SUCCESS('\nAll import processes finished.'))

    def run_importer(self, supplier_name, config):
        """A helper method to dispatch to the correct importer based on source type."""
        source_type = config.get('source_type')
        if source_type == 'json_api':
            self.handle_generic_json_importer(supplier_name, config)
        elif source_type == 'xml_api':
            self.handle_generic_xml_importer(supplier_name, config)
        elif source_type == 'csv_url':
            self.handle_generic_csv_importer(supplier_name, config)
        else:
            self.stdout.write(self.style.ERROR(f'Unknown source type for {supplier_name}: "{source_type}"'))

    def handle_generic_json_importer(self, supplier_name, config):
        load_dotenv()
        url = config['url']
        params = {}
        headers = {}
        auth_config = config.get('auth', {})
        auth_type = auth_config.get('type')
        pagination_config = config.get('pagination')
        page_number = 0
        total_items_processed = 0

        # Handle Authentication
        auth_config = config.get('auth', {})
        if auth_config.get('type') == 'api_key_param':
            api_key = os.getenv(auth_config['key_env_var'])
            if not api_key:
                self.stdout.write(self.style.ERROR(f"API key '{auth_config['key_env_var']}' not found in .env"))
                return
            params[auth_config['param_name']] = api_key
        
        elif auth_type == 'bearer_token':
            token = os.getenv(auth_config['token_env_var'])
            if not token:
                self.stdout.write(self.style.ERROR(f"Bearer token '{auth_config['token_env_var']}' not found in .env"))
                return
            headers['Authorization'] = f"Bearer {token}"

        elif auth_type == 'oauth2_client_credentials':
            token_url = auth_config.get('token_url')
            client_id = os.getenv(auth_config['client_id_env_var'])
            client_secret = os.getenv(auth_config['client_secret_env_var'])

            if not all([token_url, client_id, client_secret]):
                self.stdout.write(self.style.ERROR(f"OAuth 2.0 config is incomplete for {supplier_name}."))
                return

            try:
                self.stdout.write(f"  - Requesting OAuth 2.0 access token...")
                token_response = requests.post(
                    token_url,
                    data={'grant_type': 'client_credentials'},
                    auth=(client_id, client_secret)
                )
                token_response.raise_for_status()
                access_token = token_response.json().get('access_token')
                if not access_token:
                    self.stdout.write(self.style.ERROR(f"  - Failed to retrieve access token."))
                    return
                self.stdout.write(self.style.SUCCESS(f"  - Access token received."))
                headers['Authorization'] = f"Bearer {access_token}"
            except requests.exceptions.RequestException as e:
                self.stdout.write(self.style.ERROR(f"  - OAuth 2.0 token request failed: {e}"))
                return
        
        # Fetch Data
        pagination_config = config.get('pagination')
        page_number = 0
        total_items_processed = 0

        while True:
            params = {}
            post_data = config.get('post_data', {}).copy()
            request_method = config.get('method', 'GET').upper()

            # Add pagination parameters to the request body (for POST) or URL (for GET)
            if pagination_config and pagination_config.get('type') == 'page_number':
                page_param = pagination_config.get('param', 'page')
                if request_method == 'POST':
                    post_data[page_param] = page_number
                else:
                    params[page_param] = page_number
            
            # --- Fetch Data ---
            try:
                if page_number == 1:
                    self.stdout.write(f"  - Fetching product data (page {page_number})...")
                else:
                    self.stdout.write(f"  - Fetching product data (page {page_number})...", ending='\r')
                
                if request_method == 'POST':
                    response = requests.post(url, json=post_data, params=params, headers=headers)
                else:
                    response = requests.get(url, params=params, headers=headers)
                    
                response.raise_for_status()
                raw_data = response.json()
            except requests.exceptions.RequestException as e:
                self.stdout.write(self.style.ERROR(f"\n  - Failed to fetch product data on page {page_number}: {e}"))
                break

            # --- Process Data ---
            item_list = raw_data if not config['data_path'] else self.get_nested_json_value(raw_data, config['data_path'])
            if not isinstance(item_list, list):
                self.stdout.write(self.style.ERROR(f"\n  - Data path did not lead to a list of items."))
                break
            
            if not item_list:
                self.stdout.write(self.style.SUCCESS(f"\n  - No more results found. Ending pagination."))
                break
                
            mapping = config['field_mapping']
            for item in item_list:
                product_data = {}
                for our_field, their_field in mapping.items():
                    if callable(their_field):
                        product_data[our_field] = their_field(item)
                    elif isinstance(their_field, str):
                        if '.' in their_field:
                            value = self.get_nested_json_value(item, their_field)
                        elif their_field in item:
                            value = item.get(their_field)
                        else:
                            value = their_field # Static value
                        product_data[our_field] = value
                    else:
                        product_data[our_field] = their_field
                
                self._update_or_create_product(**product_data)
                total_items_processed += 1
            
            if not pagination_config:
                break
            page_number += 1

        self.stdout.write(self.style.SUCCESS(f"  - Total items processed for {supplier_name}: {total_items_processed}"))

    def handle_generic_xml_importer(self, supplier_name, config):
        load_dotenv()
        url = config['url']
        params = {}

        auth_config = config.get('auth', {})
        if auth_config.get('type') == 'url_params':
            # Get username from .env file
            username_key = auth_config['username_env_var']
            username = os.getenv(username_key)
            if username:
                params[auth_config['username_param']] = username
            else:
                self.stdout.write(self.style.ERROR(f"Credential '{username_key}' not found in .env"))
                return

            # Get password from .env file
            password_key = auth_config['password_env_var']
            password = os.getenv(password_key)
            if password:
                params[auth_config['password_param']] = password
            else:
                self.stdout.write(self.style.ERROR(f"Credential '{password_key}' not found in .env"))
                return
            
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            # Use response.content for XML and parse it with lxml
            root = etree.fromstring(response.content)
        except (requests.exceptions.RequestException, etree.XMLSyntaxError) as e:
            self.stdout.write(self.style.ERROR(f'Error fetching or parsing XML data: {e}'))
            return
            
        item_list = root.findall(config['data_path'])
        mapping = config['field_mapping']

        for item in item_list:
            product_data = {}
            for our_field, their_field in mapping.items():
                if callable(their_field):
                    # Handle lambda functions for complex mapping
                    product_data[our_field] = their_field(item)
                elif isinstance(their_field, str):
                    # Use findtext which safely returns None if the tag doesn't exist
                    value = item.findtext(their_field)
                    # This check handles the static 'supplier_name' value
                    if value is None and our_field == 'supplier_name':
                        product_data[our_field] = their_field
                    else:
                        product_data[our_field] = value
            
            self._update_or_create_product(**product_data)
            
    def handle_generic_csv_importer(self, supplier_name, config):
        url = config['url']
        try:
            response = requests.get(url)
            response.raise_for_status()
            # Use io.StringIO to treat the downloaded text as a file
            csv_data = io.StringIO(response.text)
            df = pd.read_csv(csv_data)
        except (requests.exceptions.RequestException, pd.errors.ParserError) as e:
            self.stdout.write(self.style.ERROR(f'Error fetching or parsing CSV data: {e}'))
            return

        mapping = config['field_mapping']

        for index, row in df.iterrows():
            product_data = {}
            for our_field, their_field in mapping.items():
                if callable(their_field):
                    product_data[our_field] = their_field(row)
                elif isinstance(their_field, str) and their_field in row:
                    product_data[our_field] = row[their_field]
                else:
                    product_data[our_field] = their_field

            self._update_or_create_product(**product_data)

    def get_nested_json_value(self, data_dict, path):
        """Navigates a nested dictionary using a dot-notation path."""
        keys = path.split('.')
        value = data_dict
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None # Path is invalid or key doesn't exist
        return value

    def get_or_create_category_from_path(self, path_string):
        """
        Takes a comma-separated string path and creates a nested category structure.
        Returns the final, most specific category object.
        """
        if not path_string or not isinstance(path_string, str):
            return None
        
        parent = None
        category_obj = None
        parts = [part.strip() for part in path_string.split(',')]
        
        for part_str in parts:
            if not part_str: continue

            part_upper = part_str.upper()
            
            category_obj, created = Category.objects.get_or_create(
                name=part_upper,
                parent=parent
            )
            parent = category_obj
            
        return category_obj
    
    def _update_or_create_product(self, **data):
        """A helper method to handle database interaction."""
        supplier_name = data.pop('supplier_name', None)
        sku = data.get('sku')

        if not sku or not supplier_name:
            self.stdout.write(self.style.WARNING(f"Skipping item due to missing SKU or supplier name."))
            return

        supplier, created = Supplier.objects.get_or_create(name=supplier_name)
        if created:
            self.stdout.write(f"Created new supplier: {supplier.name}")

        category_path = data.pop('category', None)
        category_obj = self.get_or_create_category_from_path(category_path)

        # Get the max length for CharFields from the model's metadata
        name_field = Product._meta.get_field('name')
        if hasattr(name_field, 'max_length') and name_field.max_length is not None:
            name_max_length = name_field.max_length
            if len(data.get('name', '')) > name_max_length:
                original_name = data['name']
                if isinstance(original_name, str):
                    words = original_name.split()
                    if len(words) > 30:
                        # Take the first 5 words and add an ellipsis
                        data['name'] = ' '.join(words[:30]) + '...'
                        self.stdout.write(self.style.WARNING(f"  - Shortened name for SKU {sku}: '{data['name']}'"))

        if 'promotion' in data:
            try:
                # Attempt to convert to a float.
                promo_price = float(data['promotion'])
                # If the price is 0 or less, treat it as no promotion
                data['promotion'] = promo_price if promo_price > 0 else None
            except (ValueError, TypeError):
                # If conversion fails (e.g., empty string, non-numeric text), set to None.
                data['promotion'] = None
        
        data['cost_price'] = float(data.get('cost_price', 0) or 0)
        data['cpt_stock_quantity'] = int(data.get('cpt_stock_quantity', 0) or 0)
        data['jhb_stock_quantity'] = int(data.get('jhb_stock_quantity', 0) or 0)
        data['brand'] = data.get('brand', '').upper()
        data['category'] = category_obj

        product, created = Product.objects.update_or_create(
            sku=sku,
            defaults={'supplier': supplier, **data}
        )
        status = "Created" if created else "Updated"
        self.stdout.write(f"  - {status}: {data.get('name')} ({sku})")