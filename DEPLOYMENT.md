# Deployment Guide

This project is configured for deployment on Vercel.

## Deployment Steps

1.  **Fork/Clone the Repository**: Ensure you have the code in your GitHub/GitLab/Bitbucket account.
2.  **Import to Vercel**:
    -   Go to [Vercel Dashboard](https://vercel.com/dashboard).
    -   Click "Add New..." -> "Project".
    -   Import your repository.
3.  **Configure Project**:
    -   Framework Preset: **Other** (Vercel should detect Python, but "Other" is safe).
    -   Root Directory: `./` (default).
    -   Build Command: None (Vercel automatically handles Python builds).
    -   Output Directory: None.
    -   **Environment Variables**:
        -   `DATABASE_URL`: (Optional) Connection string for your PostgreSQL database (e.g., from Neon, Supabase, Railway, etc.).
            -   Format: `postgresql://user:password@host:port/database`
            -   If not provided, the app will use an ephemeral SQLite database which will reset on every execution/deployment.
4.  **Deploy**: Click "Deploy".

## Accessing the Apps

-   **Catalog Sync API**: `https://your-project.vercel.app/catalog/docs`
-   **Vendor Risk API**: `https://your-project.vercel.app/risk/docs`

## Notes

-   **Database**: For production use, you **must** provide a `DATABASE_URL` environment variable pointing to a PostgreSQL database. SQLite support is only for local development or ephemeral testing.
-   **Cold Starts**: Serverless functions may have a slight delay on the first request after inactivity.
