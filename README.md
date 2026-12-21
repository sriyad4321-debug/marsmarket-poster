# MarsMarket Poster
Posts short videos to your own YouTube, Instagram and Threads pages through the official APIs. Free. TikTok is not included, because TikTok does not approve private upload tools.

1. Put these files in a **public** GitHub repository named `marsmarket-poster`.
2. Settings > Pages: deploy from the `main` branch. This gives each video a web link.
3. Settings > Secrets and variables > Actions: add the keys. Keys never go in files, chats or screenshots.
   - `YT_CLIENT_ID`, `YT_CLIENT_SECRET`: one Google project for all channels
   - `YT_THINGS`, `IG_THINGS`, `TH_THINGS`: one key for each place. The second part is the page name
4. Put your usernames in `pages.json`. The poster refuses to post if a key opens a different account.
5. Actions > MarsMarket Poster > Run workflow.

It checks the queue twice an hour, posts at most 24 a day per place, and never repeats a post it is unsure about. Results are in `log.json`.
Instagram and Threads keys last 60 days and must be renewed.
