# How to Remove Sourcery Extension

Sourcery is an IDE extension (for VS Code/Cursor). Here's how to remove it:

## Method 1: Remove from Cursor/VS Code UI

### In Cursor:
1. Open Cursor
2. Press `Cmd+Shift+X` (Mac) or `Ctrl+Shift+X` (Windows/Linux) to open Extensions
3. Search for "Sourcery"
4. Click the gear icon next to Sourcery extension
5. Select "Uninstall"

### In VS Code:
1. Open VS Code
2. Press `Cmd+Shift+X` (Mac) or `Ctrl+Shift+X` (Windows/Linux) to open Extensions
3. Search for "Sourcery"
4. Click the gear icon next to Sourcery extension
5. Select "Uninstall"

## Method 2: Remove via Command Line

### For VS Code:
```bash
code --uninstall-extension sourcery.sourcery
```

### For Cursor:
```bash
cursor --uninstall-extension sourcery.sourcery
```

## Method 3: Remove Settings (if any)

If Sourcery added any workspace settings, you can remove them:

1. Check `.vscode/settings.json` or `.cursor/settings.json`
2. Remove any Sourcery-related settings
3. Common settings to look for:
   - `sourcery.enable`
   - `sourcery.*` (any setting starting with sourcery)

## Verify Removal

After uninstalling:
1. Restart your IDE
2. Check Extensions panel - Sourcery should not appear
3. Any Sourcery suggestions/notifications should stop appearing

## Note

No Sourcery configuration files were found in this project, so there's nothing to remove from the codebase itself. The extension only needs to be removed from your IDE.
