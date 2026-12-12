/** Says so when the API returned only the first page of a longer list. */
export default function ListFooter({ shown, total }) {
  if (total <= shown) return null;
  return (
    <p className="list-footer">
      Showing the first {shown} of {total}. Narrow the filters to see the rest.
    </p>
  );
}
