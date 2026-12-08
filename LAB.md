# Publishing to the Lab

Everything about the Lab comes from one file: `src/content/lab.json`.

1. Put the cover image in `public/images/lab/` (WebP, about 1600 px on the long side).
2. Add one entry to `experiments`:

```json
{
  "slug": "type-in-motion",
  "title": "Type in motion",
  "category": "Motion design",
  "year": 2027,
  "format": "Loop",
  "summary": "One or two sentences about the experiment.",
  "cover": { "src": "/images/lab/type-in-motion.webp", "alt": "What the image shows", "width": 1600, "height": 1200 },
  "featured": true,
  "size": "m"
}
```

3. Run `python3 src/build.py`, commit and push.

That's all. Without any other change:
- `/lab` switches from the "warming up" state to the collection, and the category filter appears once there are two or more categories.
- The experiment gets its own active dot on the homepage map and on `/lab`. Hovering or tapping it shows the title and category; selecting it opens the experiment.
- With `"featured": true` (first three), it is also listed in the homepage Lab section.

| Field | Required | Notes |
| --- | --- | --- |
| slug | yes | Unique, lowercase, hyphens. Also its link: `/lab#slug`. |
| title, category, summary | yes | `category` must be one of `categories` in the same file. |
| year, format | no | Shown in the entry's label line. |
| cover | no | Without one, the entry shows a dotted placeholder. Any proportion works. |
| url | no | A page of its own or an external link (opens instead of `/lab#slug`). |
| featured | no | Homepage preview, up to three. |
| size | no | `s`, `m` (default) or `l`: how much room the entry takes on desktop. |
| published | no | `false` keeps a draft out of the site. |
