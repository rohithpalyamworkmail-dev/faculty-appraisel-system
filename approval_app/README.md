# Admin-only Executive UI Theme

This add-on applies an executive navy/teal/gold visual theme to the existing
`main_file.py` Admin/HoD/Principal application without editing that file or
the Faculty and Controller entry points.

## Files

- `.streamlit/config.toml` — native Streamlit theme defaults for this launcher.
- `styles.css` — visual styling and OS light/dark preference support.
- `design_tokens.py` — documented light and dark design tokens for future components.
- `theme.py` — CSS loader.
- `run_admin.py` — launcher that runs the existing `main_file.py` and injects the
  stylesheet immediately after its `st.set_page_config()` call.

## Installation

Copy the complete `admin_ui` folder into the root of the existing project, beside
`main_file.py`, `faculty_main.py`, and `main_app.py`.

The resulting layout is:

```text
project/
├── admin_ui/
│   ├── .streamlit/
│   │   └── config.toml
│   ├── design_tokens.py
│   ├── styles.css
│   ├── theme.py
│   ├── run_admin.py
│   └── README.md
├── main_file.py
├── faculty_main.py
└── main_app.py
```

## Run the Admin application

From the project root:

```bash
cd admin_ui
streamlit run run_admin.py
```

Run Faculty and Controller exactly as before, from the project root:

```bash
streamlit run faculty_main.py
streamlit run main_app.py
```

## Preserved behaviour

The launcher executes the original `main_file.py`. It does not rewrite its
sidebar, tabs, columns, database calls, approval logic, or component functions.
The existing 1:2 columns and all existing navigation remain controlled by the
original source.

## Theme behaviour and limitations

The stylesheet uses `prefers-color-scheme`, so it follows the operating system
or browser light/dark preference. This is automatic system preference, not a
new in-app toggle. Streamlit's native dataframe rendering can vary by Streamlit
version; inspect dataframe readability in both modes after installation.
No data, credentials, database policies, or approval rules are changed.
