#!/usr/bin/env python3
"""
Convert SQLAlchemy models from legacy Column() style to modern Mapped[] style
This script will update the models to use SQLAlchemy 2.0+ best practices
"""

import re
import sys
from pathlib import Path

def convert_column_to_mapped(content: str) -> str:
    """Convert old Column() declarations to new Mapped[] style"""
    
    # Pattern to match Column declarations
    column_pattern = r'(\s*)(\w+)\s*=\s*Column\((.*?)\)(?=\s*(?:#.*)?$)'
    
    def replace_column(match):
        indent = match.group(1)
        field_name = match.group(2)
        column_args = match.group(3)
        
        # Determine the type based on the column definition
        type_mapping = {
            'String': 'str',
            'Integer': 'int',
            'Boolean': 'bool',
            'DateTime': 'datetime',
            'Text': 'str',
            'Numeric': 'Decimal',
            'UUID': 'uuid.UUID',
            'Enum': None,  # Will be handled specially
        }
        
        # Handle optional fields (nullable=True)
        is_optional = 'nullable=True' in column_args
        
        # Determine base type
        mapped_type = 'str'  # default
        
        if 'UUID(' in column_args:
            mapped_type = 'uuid.UUID'
        elif 'String(' in column_args:
            mapped_type = 'str'
        elif 'Integer' in column_args:
            mapped_type = 'int'
        elif 'Boolean' in column_args:
            mapped_type = 'bool'
        elif 'DateTime(' in column_args:
            mapped_type = 'datetime'
        elif 'Text' in column_args:
            mapped_type = 'str'
        elif 'Numeric(' in column_args:
            mapped_type = 'Decimal'
        elif 'Enum(' in column_args:
            # Extract enum type from Enum(EnumClass)
            enum_match = re.search(r'Enum\((\w+)\)', column_args)
            if enum_match:
                mapped_type = enum_match.group(1)
            else:
                mapped_type = 'str'
        
        # Handle optional types
        if is_optional and mapped_type != 'bool':  # booleans with default=False are typically not optional
            final_type = f'Optional[{mapped_type}]'
        else:
            final_type = mapped_type
        
        # Create the new mapped_column declaration
        new_declaration = f'{indent}{field_name}: Mapped[{final_type}] = mapped_column({column_args})'
        
        return new_declaration
    
    # Apply the conversion
    converted = re.sub(column_pattern, replace_column, content, flags=re.MULTILINE)
    
    return converted

def update_imports(content: str) -> str:
    """Update imports to include modern SQLAlchemy imports"""
    
    # Remove old imports
    content = re.sub(r'from sqlalchemy\.ext\.declarative import declarative_base\n', '', content)
    content = re.sub(r'from sqlalchemy\.orm import Session, relationship\n', 
                    'from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship\n', content)
    
    # Update Base declaration
    content = re.sub(r'Base = declarative_base\(\)', 
                    'class Base(DeclarativeBase):\n    """Modern SQLAlchemy 2.0+ declarative base"""\n    pass', content)
    
    return content

def update_relationship_annotations(content: str) -> str:
    """Add type annotations to relationship declarations"""
    
    # Pattern for simple relationships
    simple_rel_pattern = r'(\s*)(\w+)\s*=\s*relationship\("(\w+)"([^)]*)\)'
    
    def replace_relationship(match):
        indent = match.group(1)
        field_name = match.group(2)
        related_class = match.group(3)
        args = match.group(4)
        
        # Determine if it's a list relationship (back_populates usually indicates one-to-many)
        if 'back_populates' in args and field_name.endswith('s'):
            type_annotation = f'List["{related_class}"]'
        else:
            type_annotation = f'"{related_class}"'
        
        return f'{indent}{field_name}: Mapped[{type_annotation}] = relationship("{related_class}"{args})'
    
    converted = re.sub(simple_rel_pattern, replace_relationship, content, flags=re.MULTILINE)
    return converted

def main():
    """Main conversion function"""
    
    models_file = Path("c:/Users/ryadya/OneDrive - ASSA ABLOY Group/Documents/VScode Projects/Sim-Analysis-Dashboard/backend/app/models/__init__.py")
    
    if not models_file.exists():
        print(f"Models file not found: {models_file}")
        sys.exit(1)
    
    # Read the original content
    with open(models_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("Starting SQLAlchemy models conversion...")
    
    # Apply conversions
    print("1. Updating imports...")
    content = update_imports(content)
    
    print("2. Converting Column declarations to Mapped...")
    content = convert_column_to_mapped(content)
    
    print("3. Updating relationship annotations...")
    content = update_relationship_annotations(content)
    
    # Write the converted content to a new file first for review
    output_file = models_file.parent / "models_converted.py"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Conversion complete! Review the converted file at: {output_file}")
    print("If it looks good, replace the original models file with the converted version.")

if __name__ == "__main__":
    main()
