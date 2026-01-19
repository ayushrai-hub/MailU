#!/bin/bash
# View Git History
# Pretty-print git log with various views

# Colors for output
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=== Git History Viewer ===${NC}"
echo ""
echo "Select view:"
echo "1) Compact log (oneline, last 20 commits)"
echo "2) Detailed log (last 10 commits)"
echo "3) Graph view (all branches)"
echo "4) By author"
echo "5) By file"
echo "6) Changes today"
echo "7) Changes this week"
echo "8) Release tags"
echo "9) Custom range"
echo ""
read -p "Enter choice (1-9): " choice

case $choice in
    1)
        echo ""
        echo "Compact log (last 20 commits):"
        echo ""
        git log --oneline -20
        ;;
    2)
        echo ""
        echo "Detailed log (last 10 commits):"
        echo ""
        git log -10 --pretty=format:"%C(yellow)%h%Creset %C(green)%ad%Creset %C(blue)%an%Creset %s" --date=short
        ;;
    3)
        echo ""
        echo "Graph view (all branches):"
        echo ""
        git log --graph --oneline --decorate --all -20
        ;;
    4)
        echo ""
        read -p "Enter author name: " author
        echo ""
        git log --author="$author" --oneline -20
        ;;
    5)
        echo ""
        read -p "Enter file path: " filepath
        echo ""
        git log --oneline --follow -- "$filepath"
        ;;
    6)
        echo ""
        echo "Changes today:"
        echo ""
        git log --since="midnight" --oneline
        ;;
    7)
        echo ""
        echo "Changes this week:"
        echo ""
        git log --since="1 week ago" --oneline
        ;;
    8)
        echo ""
        echo "Release tags:"
        echo ""
        git tag -l -n1
        ;;
    9)
        echo ""
        read -p "Enter commit range (e.g., HEAD~10..HEAD): " range
        echo ""
        git log --oneline "$range"
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
