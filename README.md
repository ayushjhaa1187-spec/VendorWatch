# Category Intelligence Radar

A full-stack Category Intelligence platform for SaaS founders. Tracks competitor pricing pages, changelogs, and documentation to surface strategic shifts.

## Architecture

- **Backend**: Node.js, Express, MongoDB (Mongoose), Cheerio (Scraping), Diff (Comparison).
- **Frontend**: React (Vite), Axios, Date-fns.
- **Database**: MongoDB Atlas.
- **Deployment**: Vercel (Backend), GitHub Pages (Frontend).

## Project Structure

```
/
├── backend/          # Express API & Scraper Logic
│   ├── models/       # Mongoose Schemas (Snapshot, Diff)
│   ├── scraper.js    # Daily Scraper Job
│   ├── diff_engine.js# Diff Computation Logic
│   ├── server.js     # API Server
│   └── index.js      # Entry point (Cron + Server)
├── frontend/         # React Application
│   ├── src/          # Components & App Logic
│   └── dist/         # Build output
└── package.json      # Root scripts
```

## Local Development

1. **Install Dependencies**:
   ```bash
   npm run install:all
   ```

2. **Configure Environment**:
   Create a `.env` file in `backend/`:
   ```
   MONGODB_URI=your_mongodb_connection_string
   PORT=5000
   ```

3. **Start Backend**:
   ```bash
   npm run start:backend
   ```

4. **Start Frontend**:
   ```bash
   npm run start:frontend
   ```

## Deployment Guide

### 1. Database (MongoDB Atlas)
- Create a cluster on MongoDB Atlas.
- Get the connection string (URI).
- Add it to your backend environment variables.

### 2. Backend (Vercel)
- Install Vercel CLI: `npm i -g vercel`
- Run `vercel` inside the `backend/` directory.
- Set the `MONGODB_URI` environment variable in Vercel project settings.

### 3. Frontend (GitHub Pages)
- The repo includes a GitHub Action (`.github/workflows/deploy.yml`) that automatically builds and deploys the frontend to GitHub Pages on push to main.
- Ensure you set the `VITE_API_URL` secret in GitHub repository settings to point to your deployed Vercel backend URL (e.g., `https://your-backend.vercel.app/api`).

## Features
- **Automated Daily Scraping**: Tracks changes on target URLs (default: Render Pricing).
- **Smart Diffing**: Detects text changes and summarizes additions/removals.
- **Historical Timeline**: View a feed of all detected changes over time.
