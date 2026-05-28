import ssl
ssl._create_default_https_context = ssl._create_unverified_context

import os
os.environ['SHAPE_RESTORE_SHX'] = 'YES'

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import requests

print("Загрузка карты регионов РФ...")
url_russia = 'https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/russia.geojson'
russia_geo = requests.get(url_russia).json()
gdf_russia = gpd.GeoDataFrame.from_features(russia_geo['features'])
gdf_russia = gdf_russia.set_crs('EPSG:4326')


world = gpd.read_file('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson')

name_col = None
for col in ['name', 'admin', 'admin0', 'NAME', 'ADMIN0']:
    if col in world.columns:
        name_col = col
        break

country_colors = {
    'Kazakhstan': 'lightyellow', 'China': 'orange', 'Mongolia': 'sandybrown',
    'Belarus': 'gold', 'Georgia': 'lightcyan', 'Azerbaijan': 'lightcyan',
    'North Korea': 'lightcoral', 'Poland': 'pink', 'Lithuania': 'pink',
    'Latvia': 'pink', 'Estonia': 'pink', 'Finland': 'pink', 'Norway': 'pink',
    'Ukraine': 'lightblue', 'Japan': 'thistle', 'United States': 'pink',
    'Canada': 'pink', 'Sweden': 'pink', 'Germany': 'pink',
}
world['color'] = world[name_col].map(country_colors).fillna('whitesmoke')

friendly_regions = [
    'Смоленская область', 'Республика Калмыкия', 'Астраханская область',
    'Волгоградская область', 'Республика Дагестан', 'Оренбургская область',
    'Самарская область', 'Саратовская область', 'Курганская область',
    'Тюменская область', 'Челябинская область', 'Республика Алтай',
    'Республика Тыва', 'Алтайский край', 'Новосибирская область',
    'Омская область', 'Республика Бурятия', 'Забайкальский край',
    'Приморский край', 'Хабаровский край', 'Амурская область',
    'Еврейская автономная область',
]

unfriendly_regions = [
    # Северо-Западный ФО
    'Республика Карелия', 'Калининградская область', 'Ленинградская область',
    'Мурманская область', 'Псковская область',
    # Центральный ФО (добавлены Воронежская)
    'Белгородская область', 'Брянская область', 'Курская область', 'Воронежская область',
    # Южный ФО (добавлена Ростовская)
    'Краснодарский край', 'Ростовская область',
    # Северо-Кавказский ФО
    'Кабардино-Балкарская республика', 'Карачаево-Черкесская республика',
    'Республика Ингушетия', 'Республика Северная Осетия-Алания', 'Чеченская республика',
    # Дальневосточный ФО
    'Чукотский автономный округ', 'Сахалинская область',
]

gdf_russia['type'] = 'none'
gdf_russia.loc[gdf_russia['name'].isin(friendly_regions), 'type'] = 'friendly'
gdf_russia.loc[gdf_russia['name'].isin(unfriendly_regions), 'type'] = 'unfriendly'

region_color_map = {'friendly': 'lightgreen', 'unfriendly': 'indianred', 'none': 'whitesmoke'}
gdf_russia['color'] = gdf_russia['type'].map(region_color_map)


fig, ax = plt.subplots(1, 1, figsize=(20, 14))

world.plot(ax=ax, color=world['color'], edgecolor='black', linewidth=0.2)
gdf_russia.plot(ax=ax, color=gdf_russia['color'], edgecolor='black', linewidth=0.3)

ax.set_xlim(18, 190)
ax.set_ylim(40, 82)
ax.set_axis_off()
ax.set_title('Типология приграничных регионов РФ и соседние страны', fontsize=16, pad=20)

legend_elements = [
    Patch(facecolor='lightgreen', edgecolor='black', label='Регионы с дружественными соседями'),
    Patch(facecolor='indianred', edgecolor='black', label='Регионы с недружественными соседями'),
    Patch(facecolor='whitesmoke', edgecolor='black', label='Внутренние регионы'),
]
ax.legend(handles=legend_elements, loc='upper left', fontsize=10,
          title='Тип приграничности', framealpha=0.9, bbox_to_anchor=(0.02, 0.98))

plt.savefig('russia_border_map_fixed.png', dpi=300, bbox_inches='tight')
plt.show()
