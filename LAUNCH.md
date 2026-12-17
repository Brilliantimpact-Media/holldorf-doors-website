# Launching holldorfdoors.com

The site is deployed on **Sevalla** (Brilliant Impact account → Static sites → `holldorf-doors-website`).
Preview: https://holldorf-doors-website-nizuf.sevalla.page
It pulls this repo's `main` branch and redeploys on every push (no build step, publish = repo root,
error page = `404.html`).

The domain **holldorfdoors.com** is registered at **Namecheap** (default Namecheap DNS). As of
Dec 17, 2026 it shows Namecheap's parking page and has Namecheap **email forwarding** turned on.

## 1. Namecheap: change the DNS (whoever has the Namecheap login)

Namecheap → Domain List → holldorfdoors.com → **Manage** → **Advanced DNS** → **Host Records**.

**Delete** the parking records:
- the `@` record pointing at Namecheap parking (URL Redirect, or A `162.255.119.197`)
- `CNAME` `www` → `parkingpage.namecheap.com`

**Add** these six records (TTL: Automatic). In Namecheap's Host field, use the short name.

| Type | Host | Value |
|---|---|---|
| TXT | `_cf-custom-hostname` | `770f2270-5583-4224-a2c3-9ced12133ab4` |
| TXT | `_acme-challenge` | `Bh6RvhsY_KUXO76oNjPk8JWMeNCu9dldVNv4xrsvCws` |
| A | `@` | `172.66.1.228` |
| TXT | `_cf-custom-hostname.www` | `844ab412-499b-405d-be36-38204633c2de` |
| TXT | `_acme-challenge.www` | `HZTZ-hlGsSq1Hqvnc4xGSe-JSn2Praz_LYBUJ-lqXjk` |
| A | `www` | `162.159.141.232` |

**Do not touch** the **Mail Settings / Email Forwarding** section (the MX records). Leave it as
it is so any holldorfdoors.com email forwarding keeps working.

## 2. Sevalla: confirm

Static sites → `holldorf-doors-website` → **Domains**. Both domains go from *Verification* to
*Active* once Namecheap's changes spread (usually minutes, up to a few hours). Open each domain's
**Show DNS records** and click **Refresh records**. If Sevalla shows a different value for an A
record after verifying, use Sevalla's value.

Then check https://holldorfdoors.com and https://www.holldorfdoors.com load with the padlock.

## 3. After it's live

- Turn off GitHub Pages for this repo (Settings → Pages) so there's only one copy of the site.
- Make the repo private (Settings → General → Danger Zone). Sevalla already connects through the
  GitHub app, so deploys keep working.
- Add `https://holldorfdoors.com` to the Google Business Profile website field.
- Submit `https://holldorfdoors.com/sitemap.xml` in Google Search Console.

The site code already uses `https://holldorfdoors.com/` for canonical links, share images and
the sitemap (`SITE` in `tools/build.py`).
