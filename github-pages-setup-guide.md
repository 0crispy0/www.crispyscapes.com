# Static Website on GitHub Pages + Cloudflare — Setup Guide

This guide covers everything needed to move a website off a paid host (e.g. Squarespace) onto a completely free static hosting stack: **GitHub Pages** for hosting + **Cloudflare** for domain and CDN. The result is a fast, free, professionally hosted website with a custom domain and HTTPS.

---

## What "Static" Means

A static website is just HTML, CSS, and JavaScript files — no server, no database, no WordPress. Everything runs in the visitor's browser. This works perfectly for portfolios, small business sites, and anything that doesn't need user logins or dynamic content (e.g. a shop checkout). Forms can still work via a free third-party service (covered below).

---

## Step 1 — GitHub Setup

### 1.1 Create an account
Go to [github.com](https://github.com) and create a free account.

### 1.2 Create a repository
- Click **New repository**
- Name it anything (e.g. `my-website`) — the name doesn't matter if you're using a custom domain
- Set it to **Public** (GitHub Pages requires public repos on the free plan)
- Tick **Add a README file** so the repo isn't empty
- Click **Create repository**

### 1.3 Install GitHub Desktop
[desktop.github.com](https://desktop.github.com) — this lets you push file changes without touching the command line. Much easier than git commands.

- Sign into GitHub Desktop with your GitHub account
- Clone your new repo: **File → Clone repository** → pick your repo → choose a folder on your computer

### 1.4 Add your website files
Put all your HTML, CSS, JS, and image files into the cloned folder. Structure example:
```
my-website/
├── index.html        ← homepage (must be named index.html)
├── about.html
├── contact.html
├── style.css
├── script.js
└── images/
    └── photo.jpg
```

### 1.5 Push to GitHub
In GitHub Desktop:
- You'll see all your new files listed under "Changes"
- Write a short summary (e.g. "Initial site upload")
- Click **Commit to main**
- Click **Push origin**

### 1.6 Enable GitHub Pages
- On GitHub.com, go to your repository
- Click **Settings** → **Pages** (left sidebar)
- Under **Source**, select **Deploy from a branch**
- Branch: `main`, Folder: `/ (root)`
- Click **Save**
- GitHub will give you a URL like `https://yourusername.github.io/my-website` — your site is live within a minute or two

---

## Step 2 — Domain via Cloudflare

Cloudflare Registrar sells domains at wholesale cost (no markup), and their free CDN plan is excellent. This is the best place to buy a domain if you're pairing it with GitHub Pages.

### 2.1 Buy the domain
- Go to [cloudflare.com](https://www.cloudflare.com) and create a free account
- Go to **Domain Registration → Register Domains**
- Search for your domain (e.g. `mysite.com.au` or `mysite.com`)
- Purchase it — Cloudflare will ask for contact/billing details

### 2.2 Add the domain to Cloudflare
If you bought it through Cloudflare Registrar, it's automatically in your account. If you're transferring from somewhere else (e.g. GoDaddy, Squarespace), use **Domain Registration → Transfer Domains** and follow the prompts — you'll need to unlock the domain at the old registrar first.

### 2.3 Set DNS records for GitHub Pages
In Cloudflare, go to your domain → **DNS → Records** and add the following:

**Four A records** (these point your root domain to GitHub's servers):

| Type | Name | Content | Proxy |
|------|------|---------|-------|
| A | `@` | `185.199.108.153` | Proxied (orange) |
| A | `@` | `185.199.109.153` | Proxied (orange) |
| A | `@` | `185.199.110.153` | Proxied (orange) |
| A | `@` | `185.199.111.153` | Proxied (orange) |

**One CNAME record** (makes www work):

| Type | Name | Content | Proxy |
|------|------|---------|-------|
| CNAME | `www` | `yourusername.github.io` | Proxied (orange) |

> Replace `yourusername` with your actual GitHub username.

### 2.4 Set SSL mode
In Cloudflare → **SSL/TLS → Overview**, set the mode to **Full** (not Flexible, not Full Strict). This ensures HTTPS works correctly between Cloudflare and GitHub Pages without errors.

---

## Step 3 — Tell GitHub About Your Domain

### 3.1 Add a CNAME file to your repo
In your local website folder, create a plain text file named exactly `CNAME` (no extension) containing just your domain:
```
mysite.com
```
Push this file to GitHub via GitHub Desktop. GitHub Pages reads this file to know which domain to respond to.

### 3.2 Configure the custom domain in GitHub Pages settings
- GitHub repo → **Settings → Pages**
- Under **Custom domain**, type `mysite.com` and click Save
- Tick **Enforce HTTPS** once it becomes available (may take a few minutes after DNS propagates)

DNS propagation can take anywhere from a few minutes to 24 hours, but is usually done within 30 minutes with Cloudflare.

---

## Step 4 — Making Future Changes

From now on, the workflow is:
1. Edit your HTML/CSS/JS files locally in the cloned folder
2. Open GitHub Desktop → write a commit message → Commit → Push
3. GitHub Pages rebuilds automatically — live within ~30 seconds

---

## Useful Tips and Gotchas

### Forms on a static site
Static sites can't process form submissions natively — there's no server. Use **[Formspree](https://formspree.io)** (free tier: 50 submissions/month). You create a form endpoint, add it as the form `action`, and submissions land in your email. No backend code needed.

### Sensitive files — use .gitignore
If you have any files you don't want publicly visible on GitHub (e.g. a pricing spreadsheet, notes, anything with personal info), create a `.gitignore` file in the root of your repo:
```
# Keep these local only
private-notes.txt
images/site/My Pricing.xlsx
```
GitHub Desktop will stop tracking those files. If a file was already pushed by accident, you need to remove it from Git tracking with `git rm --cached filename` in terminal — just deleting it locally isn't enough.

### Images
Keep images reasonably compressed before uploading. Tools like [Squoosh](https://squoosh.app) (free, browser-based) can reduce file sizes significantly without visible quality loss. Large uncompressed images will slow the site down.

### Google Analytics (optional, free)
Google Analytics can be added to any static site — just paste a small `<script>` tag into the `<head>` of every HTML page. Free, and gives you visitor stats.

### Cloudflare extras (all free tier)
- **Page Rules or Redirects**: redirect `www.mysite.com` → `mysite.com` if you want a canonical URL
- **Analytics**: Cloudflare's built-in analytics show bandwidth and visitor counts without needing Google
- **Cache**: Cloudflare automatically caches your static files globally, making the site fast worldwide

### No CMS — editing is manual
Unlike Squarespace/WordPress, there's no visual editor — you edit the HTML/CSS files directly. Claude can help write and edit these files, suggest design changes, fix bugs, and build new sections. Share your files in the chat to get the most useful help.

---

## Tech Stack Summary

| Layer | Tool | Cost |
|-------|------|------|
| Hosting | GitHub Pages | Free |
| Domain | Cloudflare Registrar | ~$15–25/yr (at cost) |
| CDN + DDoS | Cloudflare Free Plan | Free |
| HTTPS/SSL | Cloudflare + Let's Encrypt | Free |
| Forms | Formspree Free Tier | Free (up to 50/mo) |
| Version control | GitHub + GitHub Desktop | Free |

**Total ongoing cost: just the domain renewal (~$15–25/yr AUD depending on TLD) — versus Squarespace which runs $200–400+/yr.**
