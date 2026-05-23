# WordPress MCP Server

Model Context Protocol (MCP) server for WordPress REST API with **WP Abstracts Pro** support.

## Tools

### Standard WordPress

| Tool | Description |
|------|-------------|
| `wp_get_posts` | List posts with filters (status, category, tag, author, search) |
| `wp_get_post` | Get a single post by ID |
| `wp_create_post` | Create a new post |
| `wp_update_post` | Update an existing post |
| `wp_delete_post` | Delete / trash a post |
| `wp_get_pages` | List pages |
| `wp_create_page` | Create a new page |
| `wp_get_categories` | List categories |
| `wp_get_tags` | List tags |
| `wp_get_media` | List media library items |
| `wp_get_users` | List users (requires auth) |
| `wp_get_comments` | List comments |
| `wp_raw_request` | Send a raw request to any WP REST endpoint |

### WP Abstracts Pro

| Tool | Description |
|------|-------------|
| `wpa_get_conferences` | List conferences |
| `wpa_get_conference` | Get a single conference |
| `wpa_get_manuscripts` | List submitted abstracts/manuscripts |
| `wpa_get_manuscript` | Get a single manuscript |
| `wpa_update_manuscript_status` | Accept / reject / request revision |
| `wpa_get_reviews` | List peer reviews |
| `wpa_get_settings` | Retrieve plugin settings |

## Setup

### 1. WordPress Application Password

In WordPress admin: **Users → Profile → Application Passwords** → generate a new password.

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment variables

```bash
export WP_BASE_URL=https://your-site.com
export WP_USERNAME=your_username
export WP_PASSWORD="xxxx xxxx xxxx xxxx xxxx xxxx"
```

Or copy `.env.example` to `.env` and fill in the values.

### 4. Claude Code / Claude Desktop config

Add to your MCP config (e.g. `~/.claude/mcp_servers.json` or `claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "wordpress": {
      "command": "python",
      "args": ["/path/to/server.py"],
      "env": {
        "WP_BASE_URL": "https://your-site.com",
        "WP_USERNAME": "your_username",
        "WP_PASSWORD": "your_application_password"
      }
    }
  }
}
```

## WP Abstracts Pro endpoint fallback

The server first tries the dedicated `/wp-abstracts/v1/*` namespace. If the plugin version in use doesn't register that namespace, it falls back to the standard `/wp/v2/<cpt_slug>` routes that WordPress exposes automatically for any custom post type registered with `show_in_rest => true`.

## Security

- Always use **Application Passwords** instead of your main account password.
- Restrict the application password to the minimum required capabilities.
- Use HTTPS for `WP_BASE_URL`.
