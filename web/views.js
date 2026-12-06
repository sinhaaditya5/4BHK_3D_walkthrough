// One saved view per room, framed like the room's reference image.
// pos = [x, z] (feet), y = eye height, yaw (0 = looking toward the top of the plan / west), pitch, fov
const yawTo = (x0, z0, x1, z1) => Math.atan2(-(x1 - x0), -(z1 - z0));

export const VIEWS = [
  { id: 'entry', room: 'entry', pos: [46.3, 12.9], y: 5.3, yaw: yawTo(46.3, 12.9, 50.2, 4.0), pitch: 0.14, fov: 80, ref: 'none (shared stair hall)' },
  { id: 'living', room: 'living', pos: [35.6, 29.75], y: 6.0, yaw: yawTo(35.6, 29.75, 37.0, 14.2), pitch: -0.18, fov: 76, ref: 'living_room/*' },
  { id: 'kitchen', room: 'kitchen', pos: [24.4, 14.0], y: 5.2, yaw: yawTo(24.4, 14.0, 16.8, 28.5), pitch: -0.12, fov: 72, ref: 'kitchen_and_dining/*' },
  { id: 'utility', room: 'utility', pos: [11.4, 23.3], y: 5.2, yaw: yawTo(11.4, 23.3, 3.5, 28.8), pitch: -0.12, fov: 74, ref: 'none' },
  { id: 'master', room: 'master', pos: [24.2, 6.4], y: 5.2, yaw: yawTo(24.2, 6.4, 7.8, 5.7), pitch: -0.08, fov: 72, ref: 'master_bedroom/*' },
  { id: 'closet', room: 'closet', pos: [6.45, 13.1], y: 5.4, yaw: yawTo(6.45, 13.1, 6.45, 22.2), pitch: -0.16, fov: 82, ref: 'walk-in-closet/*' },
  { id: 'mtoilet', room: 'mtoilet', pos: [1.45, 6.6], y: 5.0, yaw: yawTo(1.45, 6.6, 7.4, 6.6), pitch: -0.2, fov: 86, ref: 'bathroom/*' },
  { id: 'lobby', room: 'lobby', pos: [29.6, 18.2], y: 5.2, yaw: yawTo(29.6, 18.2, 29.2, 7.5), pitch: 0.0, fov: 66, ref: 'none' },
  { id: 'ctoilet', room: 'ctoilet', pos: [30.55, 6.5], y: 5.0, yaw: yawTo(30.55, 6.5, 28.0, 0.8), pitch: -0.22, fov: 86, ref: 'bathroom/*' },
  { id: 'kids', room: 'kids', pos: [32.6, 7.1], y: 5.2, yaw: yawTo(32.6, 7.1, 42.8, 7.1), pitch: -0.08, fov: 74, ref: 'kids_room/*' },
  { id: 'corridor', room: 'corridor', pos: [47.6, 16.4], y: 5.2, yaw: yawTo(47.6, 16.4, 62.0, 16.4), pitch: -0.03, fov: 72, ref: 'none (arch corridor)' },
  { id: 'niche', room: 'niche', pos: [57.0, 18.15], y: 5.0, yaw: yawTo(57.0, 18.15, 57.0, 10.0), pitch: -0.08, fov: 94, ref: 'none', open: ['D12'] },
  { id: 'gaming', room: 'gaming', pos: [48.4, 21.9], y: 5.3, yaw: yawTo(48.4, 21.9, 64.0, 25.5), pitch: -0.08, fov: 74, ref: 'gaming_room/*' },
  { id: 'balcony', room: 'balcony', pos: [67.6, 21.2], y: 5.2, yaw: yawTo(67.6, 21.2, 77.0, 28.5), pitch: -0.1, fov: 74, ref: 'none' },
  { id: 'guest', room: 'guest', pos: [69.1, 9.0], y: 5.4, yaw: yawTo(69.1, 9.0, 69.1, 18.7), pitch: -0.08, fov: 76, ref: 'guest_bedroom/*' },
  { id: 'gtoilet', room: 'gtoilet', pos: [61.4, 7.7], y: 5.0, yaw: yawTo(61.4, 7.7, 53.0, 5.4), pitch: -0.2, fov: 86, ref: 'bathroom/*' },
];
export const VIEW_BY_ID = Object.fromEntries(VIEWS.map(v => [v.id, v]));
export const TOUR = ['entry', 'living', 'kitchen', 'utility', 'master', 'closet', 'mtoilet', 'lobby', 'ctoilet', 'kids', 'corridor', 'niche', 'gaming', 'balcony', 'guest', 'gtoilet'];
