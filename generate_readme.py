import subprocess
import sys
from typing import List

def get_tagged_files(tags: List[str]) -> dict:
    """
    Get the list of added and updated files between the specified tags.
    """
    if not tags:
        print("No tags provided")
        sys.exit(1)

    # Sort tags to ensure we get the correct commit range
    tags.sort()
    
    # Get changes between the first and last tag
    try:
        result = subprocess.run([
            'git', 'diff', '--name-status', f'{tags[0]}..{tags[-1]}'
        ], capture_output=True, text=True, check=True)
        
        changes = result.stdout.strip().split('\n')
        
        # Parse the changes
        added_files = []
        modified_files = []
        
        for change in changes:
            if not change:
                continue
            status, filepath = change.split('\t', 1)
            if status == 'A':
                added_files.append(filepath)
            elif status == 'M':
                modified_files.append(filepath)
                
        return {
            'added': added_files,
            'modified': modified_files
        }
    except subprocess.CalledProcessError as e:
        print(f"Error getting changes: {e}")
        sys.exit(1)

def generate_readme(changes: dict) -> str:
    """
    Generate ReadMe.md content based on the changes.
    """
    readme_content = "# File Changes Overview\n\n"
    
    if changes['added']:
        readme_content += "## Added Files\n\n"
        for file in changes['added']:
            readme_content += f"- {file}\n"
        readme_content += "\n"
    
    if changes['modified']:
        readme_content += "## Modified Files\n\n"
        for file in changes['modified']:
            readme_content += f"- {file}\n"
    
    return readme_content

def main():
    # Get tags from command line arguments
    if len(sys.argv) < 2:
        print("Usage: python generate_readme.py tag1 tag2 ...")
        sys.exit(1)
    
    tags = sys.argv[1:]
    
    # Get changes between tags
    changes = get_tagged_files(tags)
    
    # Generate ReadMe.md content
    readme_content = generate_readme(changes)
    
    # Write to ReadMe.md
    with open('ReadMe.md', 'w') as f:
        f.write(readme_content)
    
    print("ReadMe.md has been generated successfully!")

if __name__ == "__main__":
    main()
