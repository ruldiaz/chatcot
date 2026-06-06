import pandas as pd
import io
from typing import List, Dict
import re

class FileProcessor:
    @staticmethod
    def process_inventory(file_content: str, file_type: str, tenant_id: str) -> List[Dict]:
        """
        Processes a file (MD or CSV) and returns a list of dictionaries 
        ready to be indexed in the vector DB.
        """
        if file_type == "md":
            return FileProcessor._process_markdown(file_content, tenant_id)
        elif file_type == "csv":
            return FileProcessor._process_csv(file_content, tenant_id)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    @staticmethod
    def _process_markdown(content: str, tenant_id: str) -> List[Dict]:
        # Simple MD table parser
        lines = [l.strip() for l in content.strip().split("\n") if l.strip()]
        if len(lines) < 3:
            return []

        # Find the table header and separator
        # Split by | and filter out empty strings resulting from leading/trailing pipes
        columns = [col.strip() for col in lines[0].split("|") if col.strip()]
        
        data_rows = []
        for line_idx, line in enumerate(lines[2:], start=2): # Skip header and separator line
            if "|" not in line:
                continue
            
            # Extract values, preserving empty ones between pipes but ignoring leading/trailing empty ones
            values = [val.strip() for val in line.strip("|").split("|")]
            
            if len(values) >= len(columns):
                row_dict = dict(zip(columns, values))
                
                nombre = row_dict.get('Titulo', 'N/A')
                descripcion = row_dict.get('Descripcion', '')
                full_desc = f"{nombre} {descripcion}".strip()
                
                context = f"Producto: {full_desc}. " \
                          f"Codigo: {row_dict.get('Codigo', 'N/A')}. " \
                          f"Precio: {row_dict.get('Costo', 'N/A')} MXN. " \
                          f"Categoria: {row_dict.get('Categoria 1', 'N/A')}."
                
                data_rows.append({
                    "content": context,
                    "metadata": {
                        "tenant_id": tenant_id,
                        "sku": row_dict.get('Codigo', ''),
                        "price": row_dict.get('Costo', '0'),
                        "category": row_dict.get('Categoria 1', '')
                    }
                })
        
        print(f"Parsed {len(data_rows)} rows from Markdown.")
        return data_rows

    @staticmethod
    def _process_csv(content: str, tenant_id: str) -> List[Dict]:
        df = pd.read_csv(io.StringIO(content))
        data_rows = []
        for _, row in df.iterrows():
            row_dict = row.to_dict()
            
            nombre = row_dict.get('Titulo', 'N/A')
            descripcion = row_dict.get('Descripcion', '')
            full_desc = f"{nombre} {descripcion}".strip()

            context = f"Producto: {full_desc}. " \
                      f"Codigo: {row_dict.get('Codigo', 'N/A')}. " \
                      f"Precio: {row_dict.get('Costo', 'N/A')} MXN."
            
            data_rows.append({
                "content": context,
                "metadata": {
                    "tenant_id": tenant_id,
                    "sku": str(row_dict.get('Codigo', '')),
                    "price": str(row_dict.get('Costo', '0'))
                }
            })
        return data_rows
