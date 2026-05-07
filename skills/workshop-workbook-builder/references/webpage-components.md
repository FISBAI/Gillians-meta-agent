# Webpage Component Reference

## localStorage Hooks

```tsx
// Text field — persists on every keystroke
function useField(id: string) {
  const key = `fj_workbook_${id}`;
  const [val, setVal] = useState(() => localStorage.getItem(key) ?? "");
  const save = (v: string) => { setVal(v); localStorage.setItem(key, v); };
  return [val, save] as const;
}

// Checkbox — persists as "1" or "0"
function useCheck(id: string): [boolean, () => void] {
  const key = `fj_check_${id}`;
  const [checked, setChecked] = useState(() => localStorage.getItem(key) === "1");
  const toggle = () => {
    const next = !checked;
    setChecked(next);
    localStorage.setItem(key, next ? "1" : "0");
  };
  return [checked, toggle];
}
```

## Progress Bar

Place at the very top of the page, above the topbar (z-index 60):

```tsx
// 6px gold glowing bar
<div className="fixed top-0 left-0 right-0 z-[60]" style={{ height: "6px", background: "rgba(255,255,255,0.12)" }}>
  <div
    className="h-full transition-all duration-700 ease-out"
    style={{
      width: `${pct}%`,
      background: "linear-gradient(90deg, #f5c518 0%, #ffd700 60%, #ffe066 100%)",
      boxShadow: pct > 0 ? "0 0 12px 2px #f5c518, 0 0 4px 1px #ffd700" : "none",
    }}
  />
</div>
// Topbar must be offset: top: calc(4rem + 6px)
// Sidebar must be offset: top: calc(4rem + 6px)
// Main content must be offset: paddingTop: calc(4rem + 6px)
```

## Progress Tracking

Define ALL_FIELD_IDS as a flat array of every tracked ID. Use `getCompletedCount()` polling every 500ms:

```tsx
function getCompletedCount(): number {
  return ALL_FIELD_IDS.filter(id => {
    const checkVal = localStorage.getItem(`fj_check_${id}`);
    if (checkVal !== null) return checkVal === "1";
    const fieldVal = localStorage.getItem(`fj_workbook_${id}`);
    return fieldVal !== null && fieldVal.trim().length > 0;
  }).length;
}

function useProgress() {
  const [completed, setCompleted] = useState(() => getCompletedCount());
  useEffect(() => {
    const handler = () => setCompleted(getCompletedCount());
    window.addEventListener("storage", handler);
    const interval = setInterval(handler, 500);
    return () => { window.removeEventListener("storage", handler); clearInterval(interval); };
  }, []);
  const pct = Math.round((completed / TOTAL_ITEMS) * 100);
  return { completed, total: TOTAL_ITEMS, pct };
}
```

## Hero Section Input Fix

On dark (navy) backgrounds, inputs must have explicit white text:

```tsx
<input
  value={val}
  onChange={e => save(e.target.value)}
  placeholder="Enter your name"
  className="w-full border-b-2 border-white/40 focus:border-yellow-400 outline-none bg-transparent py-2 text-sm text-white placeholder-white/40 transition-colors"
/>
```

## Mindset Audit Table

Both columns must have independent tick boxes. Broke = red, Wealth = gold:

```tsx
function MindsetAuditRow({ row, i }: { row: { broke: string; wealth: string }; i: number }) {
  const [brokeChecked, toggleBroke] = useCheck(`mindset-broke-${i}`);
  const [wealthChecked, toggleWealth] = useCheck(`mindset-wealth-${i}`);
  return (
    <tr className={i % 2 === 0 ? "bg-white" : "bg-gray-50"}>
      <td className="p-3">
        <button onClick={toggleBroke} className="flex items-start gap-2 w-full text-left">
          {brokeChecked ? <CheckCircle2 className="w-4 h-4 text-red-400 flex-shrink-0 mt-0.5" /> : <Circle className="w-4 h-4 text-gray-300 flex-shrink-0 mt-0.5" />}
          <span className={`text-sm ${brokeChecked ? "line-through text-gray-400" : "text-gray-700"}`}>{row.broke}</span>
        </button>
      </td>
      <td className="p-3">
        <button onClick={toggleWealth} className="flex items-start gap-2 w-full text-left">
          {wealthChecked ? <CheckCircle2 className="w-4 h-4 flex-shrink-0 mt-0.5" style={{ color: "var(--color-gold)" }} /> : <Circle className="w-4 h-4 text-gray-300 flex-shrink-0 mt-0.5" />}
          <span className={`text-sm font-medium ${wealthChecked ? "font-bold" : "text-gray-700"}`} style={wealthChecked ? { color: "var(--color-navy)" } : {}}>{row.wealth}</span>
        </button>
      </td>
    </tr>
  );
}
```

## R10k/pm Calculator

Five sliders → four output cards + progress bar + gap analysis:

**Inputs:** commissionPerSale (R100–R9500), conversionRate (1–20%), contentPerDay (1–10), leadsPerPost (1–30), currentMonthlyRevenue (R0–R9500)

**Derived values:**
```ts
const leadsPerMonth = contentPerDay * 30 * leadsPerPost;
const salesPerMonth = Math.floor(leadsPerMonth * (conversionRate / 100));
const revenuePerMonth = salesPerMonth * commissionPerSale;
const gap = Math.max(0, 10000 - currentMonthlyRevenue);
const salesNeeded = gap > 0 ? Math.ceil(gap / commissionPerSale) : 0;
const leadsNeeded = salesNeeded > 0 ? Math.ceil(salesNeeded / (conversionRate / 100)) : 0;
const monthsToGoal = revenuePerMonth > 0 ? (revenuePerMonth >= 10000 ? 1 : Math.ceil(10000 / revenuePerMonth)) : 0;
const pctToGoal = Math.min(100, Math.round((revenuePerMonth / 10000) * 100));
```

**Output cards:** Leads/month, Sales/month, Revenue/month (gold when ≥ R10k), Months to goal (gold when ≤ 3).

## Print Styles

Add to CSS for clean black-and-white printing:

```css
@media print {
  .fj-topbar, .fj-sidebar, .fj-print-btn { display: none !important; }
  .fj-main { margin-left: 0 !important; padding-top: 0 !important; }
  .fj-section-header { background: #000 !important; color: #fff !important; }
  * { color-adjust: exact; -webkit-print-color-adjust: exact; }
}
```
