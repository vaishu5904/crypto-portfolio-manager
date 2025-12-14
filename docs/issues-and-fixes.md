🛠️ Issues and Resolutions Log
This document tracks the technical challenges encountered during the development of CoinVision and the strategies used to resolve them.

1. Modal Stacking Context Issue
Issue: The "Set Price Alert" and "Edit Coin" modals were appearing underneath the grayed-out background (backdrop), making them unclickable.

Cause: The modals were nested inside the main dashboard <div> containers. Bootstrap modals can fail to layer correctly if their parent elements have specific CSS properties like position: relative or transform.

Resolution: * Moved all Modal HTML code to the bottom of the file, outside the main content containers.

Applied custom CSS to force .modal to a z-index: 9999 and .modal-backdrop to 9998.

Updated JavaScript to use bootstrap.Modal.getOrCreateInstance() to prevent duplicate backdrop creation.

2. EPERM: Operation Not Permitted (File Restructuring)
Issue: When attempting to move the static and templates folders into the /frontend directory, VS Code threw a permission error: EPERM: operation not permitted, rename.

Cause: The files were stored in a OneDrive synced folder. OneDrive locks files while syncing, and the Flask development server was also "holding" the folders to serve the charts.

Resolution:

Stopped the Flask development server (Ctrl+C).

Paused OneDrive syncing temporarily to release the file lock.

Performed the move manually via Windows File Explorer instead of the VS Code Sidebar.

3. Broken Database and Chart Paths
Issue: After moving logic files to /backend, the application could no longer find the user database or save charts to the correct UI folder.

Cause: The code used "relative paths" (e.g., data/portfolio.db). Since the script was now running from inside the /backend folder, it looked for a data folder inside backend rather than in the project root.

Resolution:

Implemented a dynamic BASE_DIR logic using os.path.abspath(__file__) to find the project root.

Updated app.py to explicitly define the template_folder and static_folder locations in /frontend.

Updated visualization.py to save images directly into frontend/static/charts/ using absolute pathing.