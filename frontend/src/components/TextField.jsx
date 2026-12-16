export default function TextField({ id, label, error, ...props }) {
  return (
    <div className={`field ${error ? "invalid" : ""}`}>
      <label htmlFor={id}>{label}</label>
      <div className="input-wrap">
        <input aria-describedby={error ? `${id}-error` : undefined} aria-invalid={!!error} id={id} {...props} />
      </div>
      {error && <p className="field-error" id={`${id}-error`}>{error}</p>}
    </div>
  );
}
