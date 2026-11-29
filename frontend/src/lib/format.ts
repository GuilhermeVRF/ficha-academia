import type { ExerciseKind, SetData } from '@/types'

/** Step of the distance stepper, in km. */
export const DISTANCE_STEP_KM = 0.1

/** Starting block for a new cardio exercise. */
export const DEFAULT_CARDIO_SET = { weight_kg: 0, reps: 0, minutes: 20, distance_km: 0 }

export function formatWeight(value: number) {
  return String(value).replace('.', ',')
}

/** "20 min · 3,5 km", leaving out whichever part is zero. */
export function formatCardio(set: SetData) {
  const parts = []
  if (set.minutes) parts.push(`${formatWeight(set.minutes)} min`)
  if (set.distance_km) parts.push(`${formatWeight(set.distance_km)} km`)
  return parts.join(' · ') || '—'
}

/** One set as "45kg × 10", or "20 min · 3 km" for cardio. */
export function formatSet(set: SetData, kind: ExerciseKind) {
  return kind === 'cardio' ? formatCardio(set) : `${formatWeight(set.weight_kg)}kg × ${set.reps}`
}

/** Whether two sets hold the same values. */
export function sameSet(a: SetData, b: SetData) {
  return (
    a.weight_kg === b.weight_kg &&
    a.reps === b.reps &&
    (a.minutes ?? 0) === (b.minutes ?? 0) &&
    (a.distance_km ?? 0) === (b.distance_km ?? 0)
  )
}

/** Whether a set carries cardio data, for places that only have the set (e.g. a past session). */
export function isCardioSet(set: SetData) {
  return Boolean(set.minutes || set.distance_km)
}

/** Compact summary: "4×10 · 45 kg" when uniform, otherwise "45×10  50×8"; cardio blocks as "20 min · 3 km". */
export function formatSets(sets: SetData[], kind: ExerciseKind = 'strength') {
  if (kind === 'cardio' || (sets.length && sets.every(isCardioSet))) return sets.map(formatCardio).join('  ') || '—'
  const first = sets[0]
  if (!first) return '—'
  const sameWeight = sets.every((set) => set.weight_kg === first.weight_kg)
  const sameReps = sets.every((set) => set.reps === first.reps)
  if (sameWeight && sameReps) {
    const prescription = `${sets.length}×${first.reps}`
    return first.weight_kg ? `${prescription} · ${formatWeight(first.weight_kg)} kg` : prescription
  }
  if (sameWeight) {
    const reps = sets.map((set) => set.reps).join(',')
    return first.weight_kg ? `${reps} · ${formatWeight(first.weight_kg)} kg` : reps
  }
  return sets.map((set) => `${formatWeight(set.weight_kg)}×${set.reps}`).join('  ')
}
