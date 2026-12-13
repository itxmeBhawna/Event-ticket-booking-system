import { RotateCcw, Search } from "lucide-react";

const fields = [
  { name: "name", label: "Event name", placeholder: "e.g. Summer sounds" },
  { name: "venue", label: "Venue", placeholder: "City or venue" },
  { name: "category", label: "Category", placeholder: "Music, arts, food..." },
  { name: "date_from", label: "From", type: "date" },
  { name: "date_to", label: "To", type: "date" },
  { name: "min_price", label: "Min price", type: "number", placeholder: "0" },
  { name: "max_price", label: "Max price", type: "number", placeholder: "Any" },
];

export default function EventFilters({ filters, onChange, onSearch, onReset }) {
  return (
    <form
      className="rounded-2xl border border-ink/10 bg-white p-5 shadow-sm"
      onSubmit={(event) => {
        event.preventDefault();
        onSearch();
      }}
    >
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {fields.map(({ name, label, ...input }) => (
          <label className="space-y-1.5" key={name}>
            <span className="text-xs font-semibold uppercase tracking-wider text-ink/55">{label}</span>
            <input
              className="form-input"
              {...input}
              name={name}
              min={input.type === "number" ? "0" : undefined}
              step={input.type === "number" ? "1" : undefined}
              value={filters[name]}
              onChange={(event) => onChange(name, event.target.value)}
            />
          </label>
        ))}
        <div className="flex items-end gap-2 sm:col-span-2 lg:col-span-1">
          <button className="button-primary flex-1" type="submit">
            <Search size={16} /> Search
          </button>
          <button className="button-secondary px-3" type="button" onClick={onReset} aria-label="Reset filters">
            <RotateCcw size={16} />
          </button>
        </div>
      </div>
    </form>
  );
}
