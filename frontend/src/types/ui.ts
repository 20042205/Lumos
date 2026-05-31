export type ScreenId =
  | 'home'
  | 'galaxy'
  | 'search'
  | 'creator'
  | 'focus'
  | 'files'
  | 'settings'
  | 'rights'
  | 'about'

export const SETTINGS_FAMILY: readonly ScreenId[] = ['settings', 'rights', 'about'] as const

export type GlassVariant = 'default' | 'warm' | 'cool' | 'creator'
