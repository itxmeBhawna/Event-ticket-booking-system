function createPattern(bookingId, eventCode) {
  const source = `${bookingId}:${eventCode}`;
  let seed = 2166136261;
  for (const character of source) {
    seed = Math.imul(seed ^ character.charCodeAt(0), 16777619);
  }

  const bits = [1, 1, 0, 1, 0, 0, 1];
  for (let index = 0; index < 68; index += 1) {
    seed ^= seed << 13;
    seed ^= seed >>> 17;
    seed ^= seed << 5;
    bits.push(seed & 1);
  }
  bits.push(1, 0, 1, 1, 0, 1, 1);
  return bits;
}

export default function PassBarcode({ bookingId, eventCode }) {
  const bits = createPattern(bookingId, eventCode);
  const moduleWidth = 2.5;

  return (
    <svg
      aria-label={`Decorative pass barcode for booking ${bookingId}`}
      className="h-14 w-full max-w-[15rem]"
      role="img"
      viewBox={`0 0 ${bits.length * moduleWidth + 8} 56`}
      xmlns="http://www.w3.org/2000/svg"
    >
      <rect fill="#fffdf8" height="56" width={bits.length * moduleWidth + 8} />
      {bits.map((bit, index) => bit ? (
        <rect
          fill="#19201d"
          height={index < 7 || index >= bits.length - 7 ? 46 : 38}
          key={index}
          width={moduleWidth}
          x={4 + index * moduleWidth}
          y={index < 7 || index >= bits.length - 7 ? 4 : 8}
        />
      ) : null)}
    </svg>
  );
}
