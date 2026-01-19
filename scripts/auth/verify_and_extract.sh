#!/bin/bash

# Script to verify token and extract emails

cd /Users/ayushrai/MailU
source venv/bin/activate

echo "=========================================="
echo "MailU - Token Verification & Email Extraction"
echo "=========================================="
echo ""

# Verify token
echo "[1/3] Verifying OAuth token..."
python scripts/auth/verify_token.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Token verified successfully!"
    echo ""
    
    # Ask user for email extraction
    echo "[2/3] Email Extraction"
    echo ""
    echo "Do you want to extract emails?"
    echo "  1) Test with 10 emails (recommended first)"
    echo "  2) Extract all emails"
    echo "  3) Skip for now"
    echo ""
    read -p "Enter choice [1-3]: " choice
    
    case $choice in
        1)
            echo ""
            echo "Extracting 10 test emails..."
            python scripts/email_operations/fetch_full_emails.py --max 10
            ;;
        2)
            echo ""
            read -p "Enter max number of emails to extract (or press Enter for all): " max_emails
            if [ -z "$max_emails" ]; then
                max_emails=999999
            fi
            echo "Extracting up to $max_emails emails..."
            python scripts/email_operations/fetch_full_emails.py --max $max_emails
            ;;
        3)
            echo "Skipping email extraction"
            ;;
        *)
            echo "Invalid choice"
            ;;
    esac
    
    echo ""
    echo "[3/3] Next Steps:"
    echo ""
    echo "1. Start Streamlit frontend (in a new terminal):"
    echo "   cd /Users/ayushrai/MailU"
    echo "   source venv/bin/activate"
    echo "   streamlit run app.py"
    echo ""
    echo "2. Open http://localhost:8501 in your browser"
    echo ""
    echo "3. Explore your emails in the MailU dashboard!"
    
else
    echo ""
    echo "❌ Token verification failed"
    echo ""
    echo "Please re-authenticate:"
    echo "  1. Make sure backend is running: http://localhost:8080"
    echo "  2. Visit: http://localhost:8080"
    echo "  3. Complete Google consent screen"
    echo "  4. Run this script again"
fi
