"""Interactive data-explorer component for the dashboard."""

import json

import pandas as pd
from IPython.display import HTML


def make_explorer_note():
    """Return the introductory note shown above the data explorer."""
    return HTML(
        """
<div class="explorer-note">
<h3>Data Explorer</h3>
<p>
This table provides transparent access to the cleaned analytical dataset used to generate the dashboard indicators and visualizations.
It contains the merged country-year observations for tuberculosis incidence and current health expenditure.
</p>
<p>
Use the search box, year filter, country filter, sortable column headers, pagination controls, and CSV download button to explore the data.
</p>
</div>
"""
    )


def make_data_explorer(data):
    """Return the searchable, sortable, downloadable analysis table."""
    explorer_df = (
        data[
            [
                "name",
                "geo",
                "year",
                "tb_incidence",
                "health_expenditure",
            ]
        ]
        .rename(
            columns={
                "name": "Country",
                "geo": "ISO3 country code",
                "year": "Year",
                "tb_incidence": "TB incidence per 100,000 population",
                "health_expenditure": "Current health expenditure (% GDP)",
            }
        )
        .sort_values(["Country", "Year"])
        .reset_index(drop=True)
    )

    explorer_records = explorer_df.where(
        pd.notna(explorer_df),
        None,
    ).to_dict(orient="records")
    explorer_json = json.dumps(explorer_records)

    return HTML(
        f"""
<div id="data-explorer" class="data-explorer">
  <div class="explorer-toolbar">
    <div class="explorer-control">
      <label for="explorer-search">Search</label>
      <input id="explorer-search" type="search" placeholder="Search country or ISO3..." />
    </div>
    <div class="explorer-control">
      <label for="explorer-year">Year</label>
      <select id="explorer-year">
        <option value="">All years</option>
      </select>
    </div>
    <div class="explorer-control">
      <label for="explorer-country">Country</label>
      <select id="explorer-country">
        <option value="">All countries</option>
      </select>
    </div>
    <button id="explorer-download" type="button">Download CSV</button>
  </div>

  <div class="explorer-meta">
    Showing <span id="explorer-visible">0</span> of
    <span id="explorer-total">0</span> analytical rows.
    Missing values are displayed as <strong>Not available</strong>.
  </div>

  <div class="explorer-table-wrap">
    <table id="explorer-table">
      <thead>
        <tr>
          <th data-key="Country">Country</th>
          <th data-key="ISO3 country code">ISO3 country code</th>
          <th data-key="Year">Year</th>
          <th data-key="TB incidence per 100,000 population">TB incidence per 100,000 population</th>
          <th data-key="Current health expenditure (% GDP)">Current health expenditure (% GDP)</th>
        </tr>
      </thead>
      <tbody></tbody>
    </table>
  </div>

  <div class="explorer-pagination">
    <button id="explorer-prev" type="button">Previous</button>
    <span id="explorer-page">Page 1 of 1</span>
    <button id="explorer-next" type="button">Next</button>
  </div>
</div>

<script>
(function() {{
  const rows = {explorer_json};
  const pageSize = 15;
  let currentPage = 1;
  let sortKey = "Country";
  let sortDirection = "asc";

  const searchInput = document.getElementById("explorer-search");
  const yearSelect = document.getElementById("explorer-year");
  const countrySelect = document.getElementById("explorer-country");
  const table = document.getElementById("explorer-table");
  const tbody = table.querySelector("tbody");
  const visibleCount = document.getElementById("explorer-visible");
  const totalCount = document.getElementById("explorer-total");
  const pageLabel = document.getElementById("explorer-page");
  const prevButton = document.getElementById("explorer-prev");
  const nextButton = document.getElementById("explorer-next");
  const downloadButton = document.getElementById("explorer-download");

  const columns = [
    "Country",
    "ISO3 country code",
    "Year",
    "TB incidence per 100,000 population",
    "Current health expenditure (% GDP)"
  ];

  function uniqueSorted(key) {{
    return [...new Set(rows.map(row => row[key]).filter(value => value !== null && value !== undefined))]
      .sort((a, b) => String(a).localeCompare(String(b), undefined, {{ numeric: true }}));
  }}

  uniqueSorted("Year").forEach(year => {{
    const option = document.createElement("option");
    option.value = year;
    option.textContent = year;
    yearSelect.appendChild(option);
  }});

  uniqueSorted("Country").forEach(country => {{
    const option = document.createElement("option");
    option.value = country;
    option.textContent = country;
    countrySelect.appendChild(option);
  }});

  function formatValue(value, key) {{
    if (value === null || value === undefined || value === "") {{
      return "Not available";
    }}
    if (key === "TB incidence per 100,000 population") {{
      return Number(value).toLocaleString(undefined, {{ maximumFractionDigits: 1, minimumFractionDigits: 1 }});
    }}
    if (key === "Current health expenditure (% GDP)") {{
      return Number(value).toLocaleString(undefined, {{ maximumFractionDigits: 2, minimumFractionDigits: 2 }});
    }}
    return value;
  }}

  function filteredRows() {{
    const search = searchInput.value.trim().toLowerCase();
    const year = yearSelect.value;
    const country = countrySelect.value;

    return rows.filter(row => {{
      const searchText = columns
        .map(key => row[key] === null || row[key] === undefined ? "" : String(row[key]))
        .join(" ")
        .toLowerCase();
      const matchesSearch = !search || searchText.includes(search);
      const matchesYear = !year || String(row["Year"]) === year;
      const matchesCountry = !country || row["Country"] === country;
      return matchesSearch && matchesYear && matchesCountry;
    }});
  }}

  function sortedRows(data) {{
    return [...data].sort((a, b) => {{
      const av = a[sortKey];
      const bv = b[sortKey];
      if (av === null || av === undefined) return 1;
      if (bv === null || bv === undefined) return -1;
      const result = String(av).localeCompare(String(bv), undefined, {{ numeric: true }});
      return sortDirection === "asc" ? result : -result;
    }});
  }}

  function render() {{
    const filtered = sortedRows(filteredRows());
    const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
    currentPage = Math.min(currentPage, totalPages);

    const start = (currentPage - 1) * pageSize;
    const pageRows = filtered.slice(start, start + pageSize);

    tbody.innerHTML = "";
    pageRows.forEach(row => {{
      const tr = document.createElement("tr");
      columns.forEach(key => {{
        const td = document.createElement("td");
        td.textContent = formatValue(row[key], key);
        if (key !== "Country" && key !== "ISO3 country code") {{
          td.className = "numeric";
        }}
        tr.appendChild(td);
      }});
      tbody.appendChild(tr);
    }});

    visibleCount.textContent = filtered.length.toLocaleString();
    totalCount.textContent = rows.length.toLocaleString();
    pageLabel.textContent = `Page ${{currentPage}} of ${{totalPages}}`;
    prevButton.disabled = currentPage <= 1;
    nextButton.disabled = currentPage >= totalPages;
  }}

  table.querySelectorAll("th").forEach(th => {{
    th.addEventListener("click", () => {{
      const key = th.dataset.key;
      if (sortKey === key) {{
        sortDirection = sortDirection === "asc" ? "desc" : "asc";
      }} else {{
        sortKey = key;
        sortDirection = "asc";
      }}
      currentPage = 1;
      render();
    }});
  }});

  [searchInput, yearSelect, countrySelect].forEach(control => {{
    control.addEventListener("input", () => {{
      currentPage = 1;
      render();
    }});
    control.addEventListener("change", () => {{
      currentPage = 1;
      render();
    }});
  }});

  prevButton.addEventListener("click", () => {{
    currentPage -= 1;
    render();
  }});

  nextButton.addEventListener("click", () => {{
    currentPage += 1;
    render();
  }});

  downloadButton.addEventListener("click", () => {{
    const data = sortedRows(filteredRows());
    const csvRows = [
      columns.join(","),
      ...data.map(row => columns.map(key => {{
        const value = row[key] === null || row[key] === undefined ? "" : String(row[key]);
        return `"${{value.replaceAll('"', '""')}}"`;
      }}).join(","))
    ];
    const blob = new Blob([csvRows.join("\\n")], {{ type: "text/csv;charset=utf-8;" }});
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "global_health_security_analysis_data.csv";
    link.click();
    URL.revokeObjectURL(url);
  }});

  render();
}})();
</script>
"""
    )
