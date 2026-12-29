// The OpenType meta table has a 16-byte header and 12-byte data maps.
export function readSifm(wasm) {
  const length = wasm.meta_len()
  if (!length) return undefined
  const table = new DataView(wasm.memory.buffer, wasm.meta_ptr(), length)
  const count = table.getUint32(12)
  const header = 16 + count * 12
  if (table.getUint32(0) !== 1 || header > length)
    throw new Error('Invalid OpenType meta table')
  for (let i = 16; i < header; i += 12) {
    if (table.getUint32(i) !== 0x5349464d) continue // SIFM
    const offset = table.getUint32(i + 4)
    const size = table.getUint32(i + 8)
    if (offset < header || offset + size > length)
      throw new Error('Invalid SIFM record')
    const bytes = new Uint8Array(table.buffer, table.byteOffset + offset, size)
    return JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(bytes))
  }
}

export function iconCode(record, slug) {
  // Legacy playground manifests supplied the numeric code point directly.
  if (record?.icons === undefined && Number.isInteger(slug)) return slug
  const code = record?.icons?.[slug]
  if (typeof code !== 'string' || !/^U\+[0-9A-F]{4,6}$/.test(code))
    throw new Error('Missing or invalid SIFM code for ' + slug)
  const cp = Number.parseInt(code.slice(2), 16)
  if (cp > 0x10ffff || (cp >= 0xd800 && cp <= 0xdfff))
    throw new Error('Invalid Unicode character for ' + slug)
  return cp
}

export function codeGrid(record, em) {
  // Only the legacy Code 7 specimen has a known implicit cell width.
  if (record === undefined && em % 2 === 0)
    return { cellWidth: em / 2, maxCells: 7 }
  if (
    record?.schemaVersion !== 1 ||
    record.variant !== 'code' ||
    record.unitsPerEm !== em ||
    !Number.isInteger(record.cellWidth) ||
    record.cellWidth <= 0 ||
    !Number.isInteger(record.maxCells) ||
    record.maxCells < 1 ||
    record.maxCells > 7
  )
    throw new Error('Invalid or unsupported SIFM grid for Code 7')
  return record
}
