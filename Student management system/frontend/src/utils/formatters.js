export function getTodayIso() {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

export function formatDate(value) {
  if (!value) return "-";
  const dateStr = String(value).slice(0, 10);
  const parts = dateStr.split("-");
  if (parts.length !== 3) return value;
  const date = new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleDateString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

export function formatPercentage(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return "-";
  }
  return `${Number(value).toFixed(1)}%`;
}

export function formatMarkCell(entry) {
  if (!entry || entry.obtained === null || entry.obtained === undefined) {
    return "-";
  }
  return `${entry.obtained} / ${entry.max}`;
}

export function formatFullName(student) {
  if (!student) return "";
  if (student.name) return student.name;
  return [student.first_name, student.last_name].filter(Boolean).join(" ");
}

export function capitalize(str) {
  if (!str) return "-";
  return str.charAt(0).toUpperCase() + str.slice(1);
}
