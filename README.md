# Pulchowk Notice API

A small GitHub Actions scraper that publishes Pulchowk Campus general notices as JSON using GitHub Pages.

## Setup

1. Create a GitHub repository and upload/extract these files into its root.
2. In **Settings → Pages**, set the build and deployment source to **GitHub Actions**.
3. Open **Actions → Pulchowk Notice Scraper** and run the workflow manually.
4. After a successful deployment, the JSON endpoint will be:

   `https://YOUR-USERNAME.github.io/YOUR-REPOSITORY/notices.json`

The workflow is scheduled to run every 10 minutes. GitHub may delay scheduled runs, and scheduled workflows run from the repository's default branch.

## Important SSL note

`scrape.py` currently uses `verify=False` only as a temporary workaround for the expired SSL certificate reported by the campus website. This disables certificate verification. Ask campus IT to renew the certificate, then remove `verify=False` and the warning-suppression lines.

## Notes

- The scraper currently checks the general-notices listing page only.
- It extracts article titles, dates, notice URLs, and PDF links found inside each listing article.
- If the website changes its HTML structure, selectors may need updating.
- This is a periodically refreshed static JSON endpoint, not a continuously running server.
