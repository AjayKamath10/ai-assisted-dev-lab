import Button from "./Button";
import "./Pagination.css";

export default function Pagination({ page, pages, total, onPageChange }) {
  const safePages = Math.max(1, pages || 1);
  const safePage = Math.min(Math.max(1, page || 1), safePages);

  return (
    <nav className="pagination" aria-label="Pagination">
      <span>
        Showing page {safePage} of {safePages} ({total} total)
      </span>
      <div className="pagination__controls">
        <Button
          variant="secondary"
          size="sm"
          disabled={safePage <= 1}
          onClick={() => onPageChange(safePage - 1)}
        >
          Previous
        </Button>
        <span className="pagination__status">
          Page {safePage} of {safePages}
        </span>
        <Button
          variant="secondary"
          size="sm"
          disabled={safePage >= safePages}
          onClick={() => onPageChange(safePage + 1)}
        >
          Next
        </Button>
      </div>
    </nav>
  );
}
