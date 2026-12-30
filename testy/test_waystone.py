import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'));sys.stdout.reconfigure(encoding='utf8')
from waystone import ocen,profil_z,OGOLNY,PROFIL,REGULY

def mapa(*mody,rzad='Rare',rv=3,dopisek=''):
    return ('Item Class: Waystones\nRarity: '+rzad+'\nGhost Navigation\nWaystone (Tier 10)\n--------\n'
        f'Revives Available: {rv}\nWaystone Drop Chance: +60% (augmented)\nItem Rarity: +25% (augmented)\nPack Size: +12% (augmented)\n'
        '--------\nItem Level: 79\n--------\n'+'\n'.join(mody)+dopisek+
        '\n--------\nCan be used in a Map Device, allowing you to enter a Map. Waystones can only be used once.\n')

# bezpieczna
w=ocen(mapa('{ Suffix Modifier "of Toughness" (Tier: 1) }','+32(30-34)% Monster Elemental Resistances',
    '{ Suffix Modifier "of Armour" (Tier: 1) }','Monsters are Armoured','(Armoured enemies take reduced physical damage)'))
assert w['werdykt']=='dobra' and not w['zle'] and not w['nieznane'],w
assert w['tier']==10 and w['wskrzeszenia']==3 and 'Szansa na Waystone +60%' in w['dobre'] and len(w['dobre'])==3

# grozna
g=mapa('{ Prefix Modifier "A" (Tier: 1) — Elemental }','-7(-8--6)% maximum Player Resistances','Players are periodically Cursed with Elemental Weakness',
    'Players have 38(40-36)% less Recovery Rate of Life and Energy Shield','Monsters deal 17(15-19)% of Damage as Extra Chaos',rv=0,dopisek='\n--------\nCorrupted')
w=ocen(g)
assert w['werdykt']=='nie' and (3,'Maksymalne odporności -7%') in w['zle'] and not w['nieznane'],w
assert ocen(g,OGOLNY)['werdykt']=='nie' and w['opis'].startswith('Nie wchodź')

# niezidentyfikowana, biala, nie-mapa
w=ocen(mapa(dopisek='Unidentified'))
assert w['werdykt']=='uwazaj' and 'zidentyfikuj' in w['opis'],w
w=ocen('Item Class: Waystones\nRarity: Normal\nWaystone (Tier 1)\n--------\nRevives Available: 5\n--------\nItem Level: 65\n--------\nCan be used in a Map Device.\n')
assert w['werdykt']=='dobra' and not w['zle'] and not w['nieznane'] and w['tier']==1,w
assert ocen('jakis tekst') is None and ocen('') is None
assert ocen('Item Class: Rings\nRarity: Rare\nX\nSapphire Ring\n--------\n+10% to Cold Resistance\n') is None

# bez naglowkow i zakresow
w=ocen(mapa('Monster Damage Penetrates 13% Elemental Resistances','Monsters have 220% increased Critical Hit Chance',
    'Monsters have +23% Critical Damage Bonus').replace('\n','\r\n'))
assert w['werdykt']=='uwazaj' and (3,'Potwory przebijają odporności o 13%') in w['zle'] and len(w['zle'])==2 and not w['nieznane'],w

# kazda rodzina modow z poe2db (bez i z zakresem)
RODZINY='''Rare Monsters have 1 additional Modifiers
10% increased Waystones found in Area
25% increased Rare Monsters
Monsters deal 7(5-9)% of Damage as Extra Fire
Monsters deal 12(10-14)% of Damage as Extra Cold
Monsters deal 17% of Damage as Extra Lightning
Monsters deal 22(20-24)% of Damage as Extra Chaos
Monsters have 16% more Effectiveness
15% more Waystones found in Area
14% more Rarity of Items found in this Area
8% more Pack size
23(20-24)% increased Monster Damage
25% more Magic and Rare Monsters
Rare Monsters have 25% more chance of Monster Modifiers
Monsters have 13(10-15)% increased Attack, Cast and Movement Speed
Monsters have 280(260-300)% increased Critical Hit Chance
Monsters have +28(26-30)% Critical Damage Bonus
28(26-30)% more Monster Life
+37(35-40)% Monster Elemental Resistances
Monsters are Armoured
Monsters are Evasive
Monsters gain 20(12-25)% of maximum Life as Extra maximum Energy Shield
Monsters have 37(34-40)% chance to Poison on Hit
Monsters have 22(20-25)% chance to inflict Bleeding on Hit
Monsters have 75(70-79)% increased Ailment Threshold
Monsters have 65(60-69)% increased Stun Threshold
Monsters Break Armour equal to 28(25-30)% of Physical Damage dealt
Monsters have 35(30-40)% increased Accuracy Rating
Monsters have 95(90-100)% increased Stun Buildup
Monster have 110(100-119)% increased Elemental Ailment Application
Monsters fire 3 additional Projectiles
Monsters have 50% increased Area of Effect
Players are periodically Cursed with Enfeeble
Players are periodically Cursed with Temporal Chains
Players are periodically Cursed with Elemental Weakness
Area has patches of Ignited Ground
Area has patches of Chilled Ground
Area has patches of Shocked Ground
Monster Damage Penetrates 13(12-14)% Elemental Resistances
-7(-8--6)% maximum Player Resistances
Players gain 32(35-30)% reduced Flask Charges
Players have 38(40-36)% less Recovery Rate of Life and Energy Shield
Players have 27(30-25)% less Cooldown Recovery Rate
Monsters take 28(26-30)% reduced Extra Damage from Critical Hits
45(50-40)% less effect of Curses on Monsters
35(30-40)% increased Quantity of Waystones found in Map
20(18-30)% increased Quantity of Waystones dropped by Map Bosses
Players in Area are 15% Delirious (enchant)
Abyssal Monsters grant 75(50-100)% increased Experience
Area contains 2(2-3) additional Abysses
Abysses spawn 75(50-100)% increased Monsters
3 additional Rare Monsters are spawned from Abysses
Area is overrun by the Abyssal
Area contains 16(14-18) additional Abysses
Abysses lead to an Abyssal Boss
Area contains 1 additional Incubator Queens
Abyss Pits have 60(50-80)% chance to spawn all Monsters as at least Magic
Abyss Cracks have 50(40-60)% chance to spawn all Monsters as at least Magic
Abysses lead to an Abyssal Depths
Abyssal Monsters have increased Difficulty and Reward for each closed Pit
Abyss Pits in Area always have Rewards
Natural Rare Monsters in Area have 1 extra Abyssal Modifiers
Natural Rare Monsters in Area Eat the Souls of slain Monsters in their Presence
Players steal the Eaten Souls of Slain Rare Monsters in Area
Players and their Minions deal no damage for 3 out of every 10 seconds
Players have 3% less Movement and Skill Speed for each time they've used a Skill Recently
Monsters inflict 1 Grasping Vines on Hit
Players are Marked for Death for 10 seconds
after killing a Rare or Unique monster
Area has patches of Mana Siphoning Ground'''.split('\n')
for x in RODZINY:
    for p in (PROFIL,OGOLNY):
        w=ocen(mapa(x),p)
        assert w['nieznane']==[],(x,w['nieznane'])
uzyte={k for x in RODZINY for k,rx,o in REGULY if rx.search(x)}
assert {k for k,_,_ in REGULY}<=uzyte,{k for k,_,_ in REGULY}-uzyte

# wymyslony mod
w=ocen(mapa('Monsters summon 3 Angry Geese on Death'))
assert w['nieznane']==['Monsters summon 3 Angry Geese on Death'] and w['werdykt']=='uwazaj' and 'nie znam' in w['opis'],w

# profile
m=mapa('Monsters are Armoured')
assert not ocen(m)['zle'] and ocen(m,OGOLNY)['zle'] and ocen(m,profil_z({'pancerni':3}))['werdykt']=='uwazaj'
# werdykt licza tylko czerwone: 0 / 1 / 2 / 3
CZ=['-7% maximum Player Resistances','Monster Damage Penetrates 13% Elemental Resistances','Monsters have 220% increased Critical Hit Chance\nMonsters have +23% Critical Damage Bonus']
ZO=['Monsters deal 17% of Damage as Extra Fire','Monsters have 30% chance to Poison on Hit','Monsters are Evasive']
for ile,og,li in((0,'dobra','dobra'),(1,'uwazaj','uwazaj'),(2,'nie','uwazaj'),(3,'nie','nie')):
    m=mapa(*CZ[:ile],*ZO,rv=0);assert (ocen(m,OGOLNY)['werdykt'],ocen(m)['werdykt'])==(og,li),(ile,ocen(m,OGOLNY),ocen(m))
kol=lambda x,p:max([w for w,_ in ocen(mapa(x),p)['zle']],default=0)
for x,og,li in(('Players are periodically Cursed with Elemental Weakness',3,3),('Players have 38% less Recovery Rate of Life and Energy Shield',3,3),('Players and their Minions deal no damage for 3 out of every 10 seconds',3,3),
    ('Monsters have 20% chance to inflict Bleeding on Hit',2,1),('Monsters have 30% chance to Poison on Hit',2,1),('45% less effect of Curses on Monsters',2,2),('Monsters inflict 1 Grasping Vines on Hit',2,2),('Area is overrun by the Abyssal',2,2),('28% more Monster Life',1,1)):
    assert (kol(x,OGOLNY),kol(x,PROFIL))==(og,li),x
assert '(groźne przy Energy Shield)' in ocen(mapa(ZO[1]),OGOLNY)['zle'][0][1] and '(' not in ocen(mapa(ZO[1]))['zle'][0][1]
print('waystone OK')
