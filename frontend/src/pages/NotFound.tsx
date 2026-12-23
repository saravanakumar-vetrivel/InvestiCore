import { Link } from "react-router-dom";
export function NotFound() {
  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center p-6 text-center">
      <h1 className="text-3xl font-bold text-white">404</h1>
      <p className="mt-2 text-slate-400">Investigation page not found.</p>
      <Link to="/" className="mt-4 text-sm text-violet-400 hover:underline">Return to Dashboard</Link>
    </div>
  );
}
