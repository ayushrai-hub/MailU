#!/usr/bin/env python3
"""
Script to add deletion protection notice to all markdown and prompt files.
"""

import os
import re
from pathlib import Path

# Deletion protection notice
NOTICE = """🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

"""

def has_notice(content: str) -> bool:
    """Check if file already has the deletion protection notice."""
    return "FILE DELETION PROTECTION" in content or "🚨 CRITICAL: FILE DELETION PROTECTION" in content


def add_notice_to_markdown(content: str) -> str:
    """Add deletion protection notice to markdown file."""
    if has_notice(content):
        return content
    
    # If file starts with a heading, add notice after it
    lines = content.split('\n')
    if lines and lines[0].startswith('#'):
        # Find the first non-empty line after the heading
        insert_pos = 1
        while insert_pos < len(lines) and not lines[insert_pos].strip():
            insert_pos += 1
        lines.insert(insert_pos, "")
        lines.insert(insert_pos, NOTICE.strip())
        return '\n'.join(lines)
    else:
        # Add at the very beginning
        return NOTICE + content


def add_notice_to_python(content: str) -> str:
    """Add deletion protection notice to Python file docstring."""
    if has_notice(content):
        return content
    
    # Find the first docstring (triple quotes)
    pattern = r'("""[^"]*""")|(\'\'\'[^\']*\'\'\')'
    match = re.search(pattern, content, re.DOTALL)
    
    if match:
        # Add notice to docstring
        docstring = match.group(0)
        if '"""' in docstring:
            new_docstring = docstring.replace('"""', '"""\n\n' + NOTICE.strip() + '\n', 1)
        else:
            new_docstring = docstring.replace("'''", "'''\n\n" + NOTICE.strip() + "\n", 1)
        return content.replace(docstring, new_docstring)
    
    return content


def process_file(file_path: Path):
    """Process a single file to add deletion protection notice."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if has_notice(content):
            print(f"  ✓ Already has notice: {file_path}")
            return
        
        # Determine file type
        if file_path.suffix == '.md':
            new_content = add_notice_to_markdown(content)
        elif file_path.suffix == '.py' and 'prompt' in file_path.name.lower():
            new_content = add_notice_to_python(content)
        else:
            return  # Skip non-markdown, non-prompt files
        
        # Write back
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print(f"  ✓ Added notice to: {file_path}")
        
    except Exception as e:
        print(f"  ✗ Error processing {file_path}: {e}")


def main():
    """Main function to process all files."""
    project_root = Path(__file__).parent.parent.parent
    print(f"Processing files in: {project_root}")
    
    # Find all markdown files (excluding venv)
    md_files = list(project_root.rglob("*.md"))
    md_files = [f for f in md_files if 'venv' not in str(f) and '.pytest_cache' not in str(f)]
    
    # Find all prompt Python files
    prompt_files = list(project_root.rglob("*prompt*.py"))
    prompt_files = [f for f in prompt_files if 'venv' not in str(f)]
    
    all_files = md_files + prompt_files
    
    print(f"\nFound {len(md_files)} markdown files and {len(prompt_files)} prompt files")
    print(f"Total files to process: {len(all_files)}\n")
    
    for file_path in sorted(all_files):
        process_file(file_path)
    
    print(f"\n✓ Processed {len(all_files)} files")


if __name__ == "__main__":
    main()
