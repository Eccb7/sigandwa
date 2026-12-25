# Sigandwa website

Next.js, React and Tailwind. `npm run dev` starts it at http://localhost:3000 and expects the API at
http://localhost:8000/api/v1. Set `NEXT_PUBLIC_API_URL` to use another address.

- `app/`: one folder for each page
- `components/`: shared parts. `EventPanel` shows one event, `charts` holds the chart pieces
- `lib/`: API access, types and date formatting

Run `npm run lint` and `npm run build` before you commit.
