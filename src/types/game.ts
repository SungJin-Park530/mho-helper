export type ElementType = 'NONE' | 'FIRE' | 'WATER' | 'THUNDER' | 'ICE' | 'DRAGON';
export type EquipPart = 'GREATSWORD' | 'LONGSWORD' | 'BOW' | 'HEAD' | 'CHEST' | 'ARMS' | 'WAIST' | 'LEGS';

export interface SkillEffect {
  level: number;
  statType: 'ATTACK' | 'ELEMENT' | 'AFFINITY' | 'CRIT_DAMAGE';
  targetElement: ElementType | 'ALL';
  flatValue: number;
  multiplier: number;
}

export interface Skill {
  id: string;
  name: string;
  category: string;
  maxLevel: number;
  description: string;
  effects: SkillEffect[];
}

export interface EquipmentSkill {
  skillId: string;
  level: number;
}

export interface Equipment {
  id: string;
  name: string;
  type: 'WEAPON' | 'ARMOR';
  part: EquipPart;
  rarity: number;
  baseAttack: number;
  baseDefense: number;
  affinity: number;
  elementType: ElementType;
  elementValue: number;
  slots: number[];
  skills: EquipmentSkill[]; // Equipment_Skills 시트가 병합되어 들어감
}

export interface ShopPackage {
  id: string;
  name: string;
  storeType: 'IN_APP' | 'WEB_SHOP';
  priceKrw: number;
  currencyId: string;
  amount: number;
  bonusCurrencyId: string;
  bonusAmount: number;
  limitType: 'FIRST_TIME' | 'MONTHLY' | 'UNLIMITED';
}

export interface GameDatabase {
  updatedAt: string;
  skills: Record<string, Skill>;
  equipments: Equipment[];
  packages: ShopPackage[];
  currencyRates: { from: string; to: string; ratio: number }[];
}