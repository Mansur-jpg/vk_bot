import json
import random
from vk_api import VkApi
from vk_api.longpoll import VkLongPoll, VkEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from PERSONAL_DATA import VK_TOKEN, GROUP_ID

players = {}

SCENES = {
    'start': {
        'text': (
            'Ты открываешь глаза и видишь знакомый кубический мир. '
            'Солнце высоко, но до ночи осталось не так много времени. '
            'В этом мире нужно успеть сделать что-то важное до заката. '
            'Что выберешь?'
        ),
        'actions': [
            ('Сделать кровать', 'bed', {'action': 'bed'}),
            ('Построить домик', 'house', {'action': 'house'}),
            ('Пойти в шахту', 'mine', {'action': 'mine'}),
            ('Пойти в деревню', 'village', {'action': 'village'}),
        ]
    },
    'bed': {
        'text': (
            'Ты наспех сколотил кровать из досок и шерсти. '
            'Шерсть пришлось искать по окрестностям — и ты случайно набрёл на сломанный портал в берёзовой роще. '
            'Он тихо гудел, но был засыпан землёй. Ты решил не трогать его. '
            'Кровать готова.'
        ),
        'actions': [
            ('Построить домик', 'house', {'action': 'house'}),
            ('Пойти в шахту', 'mine', {'action': 'mine'}),
            ('Пойти в деревню', 'village', {'action': 'village'}),
            ('Сделать алмазную броню', 'diamond_armor', {'action': 'diamond_armor'}),
        ]
    },
    'house': {
        'text': (
            'Ты построил небольшой дом из дуба и булыжника. '
            'Пока строил, забрался на красивый холм в берёзовом биоме — оттуда открывался вид на весь мир. '
            'Ты поставил дверь, факелы и сундук. Дом готов.'
        ),
        'actions': [
            ('Сделать кровать', 'bed', {'action': 'bed'}),
            ('Пойти в шахту', 'mine', {'action': 'mine'}),
            ('Пойти в деревню', 'village', {'action': 'village'}),
            ('Сделать алмазную броню', 'diamond_armor', {'action': 'diamond_armor'}),
        ]
    },
    'mine': {
        'text': (
            'Ты спустился в шахту. Факел освещает каменные стены, кирка стучит по руде. '
            'Внезапно из темноты выходит крипер. Ты успел отскочить и заблокировать проход камнем. '
            'Сердце колотится, но ты выбрался с ресурсами: железо, уголь, немного золота и пара алмазов. '
            'Теперь у тебя есть материал для брони.'
        ),
        'actions': [
            ('Сделать кровать', 'bed', {'action': 'bed'}),
            ('Построить домик', 'house', {'action': 'house'}),
            ('Пойти в деревню', 'village', {'action': 'village'}),
            ('Сделать алмазную броню', 'diamond_armor', {'action': 'diamond_armor'}),
        ]
    },
    'village': {
        'text': (
            'Ты дошёл до деревни. Дома из дуба, поля пшеницы, жители торгуют. '
            'Но тут ты случайно задел голема — и он погнался за тобой. '
            'Ты убежал, перепрыгнув через забор, и спрятался за домом. '
            'Голем успокоился. В заброшенном доме на краю деревни ты нашёл сундук с хлебом и семенами. '
            'Хлеб пригодится в дороге.'
        ),
        'actions': [
            ('Сделать кровать', 'bed', {'action': 'bed'}),
            ('Построить домик', 'house', {'action': 'house'}),
            ('Пойти в шахту', 'mine', {'action': 'mine'}),
            ('Сделать алмазную броню', 'diamond_armor', {'action': 'diamond_armor'}),
        ]
    },
    'diamond_armor': {
        'text': (
            'Ты достал алмазы из шахты и выковал алмазную броню. '
            'Она блестит на солнце, и ты чувствуешь себя почти неуязвимым. '
            'Теперь ночь не так страшна.'
        ),
        'actions': [
            ('Сделать кровать', 'bed', {'action': 'bed'}),
            ('Построить домик', 'house', {'action': 'house'}),
            ('Пойти в деревню', 'village', {'action': 'village'}),
        ]
    },
    'ending': {
        'text': (
            'Солнце садится за горизонт. Небо становится оранжевым, потом фиолетовым. '
            'Ты стоишь на холме и смотришь, как мир погружается в темноту. '
            'Где-то вдалеке слышны звуки мобов, но ты в безопасности. '
            'Приятно поиграли. Зайдём завтра в этот мир.'
        ),
        'actions': []
    }
}

ITEMS = {
    'bed': 'шерсть',
    'house': 'дубовые доски',
    'mine': 'алмазы',
    'village': 'хлеб',
    'diamond_armor': 'алмазная броня',
}

POINTS = {
    'bed': 10,
    'house': 15,
    'mine': 20,
    'village': 15,
    'diamond_armor': 25,
}

ACTIONS_PER_DAY = 3


def load_players():
    global players
    try:
        f = open('players.json', 'r', encoding='utf-8')
        raw = json.load(f)
        f.close()
        players = {}
        for key in raw:
            players[int(key)] = raw[key]
    except FileNotFoundError:
        players = {}
    except json.JSONDecodeError:
        players = {}


def save_players():
    raw = {}
    for key in players:
        raw[str(key)] = players[key]
    f = open('players.json', 'w', encoding='utf-8')
    json.dump(raw, f, ensure_ascii=False, indent=2)
    f.close()


def get_player(user_id):
    if user_id not in players:
        return None
    return players[user_id]


def build_main_keyboard():
    keyboard = VkKeyboard(one_time=False)
    keyboard.add_button('Начать', color=VkKeyboardColor.POSITIVE)
    keyboard.add_button('Статус', color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    keyboard.add_button('Помощь', color=VkKeyboardColor.SECONDARY)
    keyboard.add_button('Выход', color=VkKeyboardColor.NEGATIVE)
    return keyboard.get_keyboard()


def build_scene_keyboard(actions):
    keyboard = VkKeyboard(inline=True)
    for i, (label, target, payload) in enumerate(actions):
        if i > 0 and i % 3 == 0:
            keyboard.add_line()
        keyboard.add_button(label, color=VkKeyboardColor.PRIMARY, payload=payload)
    return keyboard.get_keyboard()


def send_message(vk, peer_id, text, keyboard=None):
    vk.messages.send(
        peer_id=peer_id,
        message=text,
        keyboard=keyboard,
        random_id=random.randint(1, 10**9)
    )


def get_available_actions(player):
    scene_code = player['current_scene']
    if scene_code not in SCENES:
        return []

    actions = SCENES[scene_code]['actions']
    available = []

    for label, target, payload in actions:
        action_code = payload.get('action')
        if action_code == 'diamond_armor':
            if 'алмазы' not in player['inventory']:
                continue
        available.append((label, target, payload))
    return available


def show_scene(user_id):
    player = get_player(user_id)
    if player is None:
        return 'Сначала напиши «начать».', None

    scene_code = player['current_scene']
    if scene_code not in SCENES:
        return 'Сцена не найдена. Напиши «сброс».', None

    scene = SCENES[scene_code]
    text = scene['text']

    if player['inventory'] != []:
        text += '\n\nИнвентарь: ' + ', '.join(player['inventory'])
    if player['points'] != 0:
        text += '\nОчки: ' + str(player['points'])
    text += '\n\nДействий осталось: ' + str(ACTIONS_PER_DAY - player['actions_done'])

    available = get_available_actions(player)
    keyboard = None
    if available != []:
        keyboard = build_scene_keyboard(available)
    return text, keyboard


def process_message(vk, user_id, text, payload=None):
    text = text.lower().strip()
    player = get_player(user_id)

    if text == 'помощь':
        send_message(vk, user_id,
            'Это медитативный квест в духе Minecraft. '
            'Ты появляешься в мире и должен успеть сделать три важных дела до ночи. '
            'Выбирай мудро.\n\n'
            'Команды:\n'
            'начать — начать или продолжить\n'
            'статус — имя, сцена, очки, инвентарь\n'
            'сброс — удалить прогресс\n'
            'меню — показать кнопки\n'
            'выход — скрыть клавиатуру',
            build_main_keyboard())
        return

    if text == 'меню':
        send_message(vk, user_id, 'Главное меню:', build_main_keyboard())
        return

    if text == 'выход':
        send_message(vk, user_id, 'Клавиатура скрыта. Напиши «начать», чтобы вернуться.', VkKeyboard.get_empty_keyboard())
        return

    if text == 'статус':
        if player is None:
            send_message(vk, user_id, 'Ты ещё не в игре. Напиши «начать».')
            return
        inv = ', '.join(player['inventory']) if player['inventory'] != [] else 'пусто'
        send_message(vk, user_id,
            'Имя: ' + player['user_name'] + '\n'
            'Сцена: ' + player['current_scene'] + '\n'
            'Очки: ' + str(player['points']) + '\n'
            'Инвентарь: ' + inv + '\n'
            'Действий сделано: ' + str(player['actions_done']) + ' из ' + str(ACTIONS_PER_DAY))
        return

    if text == 'сброс':
        if player is None:
            send_message(vk, user_id, 'Нечего сбрасывать. Напиши «начать».')
            return
        player['state'] = 'confirm_reset'
        save_players()
        send_message(vk, user_id, 'Ты уверен? Напиши «да» для сброса или «нет» для отмены.')
        return

    if text == 'начать':
        if player is None:
            players[user_id] = {
                'user_name': '',
                'state': 'registration',
                'current_scene': 'start',
                'inventory': [],
                'points': 0,
                'actions_done': 0,
            }
            save_players()
            send_message(vk, user_id, 'Как тебя зовут? Напиши имя или никнейм.')
            return
        if player['state'] == 'registration':
            send_message(vk, user_id, 'Ты ещё не представился. Напиши имя.')
            return
        if player['state'] == 'confirm_reset':
            send_message(vk, user_id, 'Сначала подтверди сброс: «да» или «нет».')
            return
        if player['state'] == 'finished':
            send_message(vk, user_id, 'Ты уже закончил этот день. Напиши «сброс», чтобы начать заново.')
            return
        text, keyboard = show_scene(user_id)
        send_message(vk, user_id, text, keyboard)
        return

    if player is None:
        send_message(vk, user_id, 'Привет! Это медитативный квест в духе Minecraft. Напиши «начать» или нажми кнопку.', build_main_keyboard())
        return

    if player['state'] == 'registration':
        if text == '':
            send_message(vk, user_id, 'Имя не может быть пустым. Напиши имя.')
            return
        player['user_name'] = text
        player['state'] = 'playing'
        save_players()
        text, keyboard = show_scene(user_id)
        send_message(vk, user_id, 'Привет, ' + player['user_name'] + '!\n\n' + text, keyboard)
        return

    if player['state'] == 'confirm_reset':
        if text == 'да':
            del players[user_id]
            save_players()
            send_message(vk, user_id, 'Прогресс удалён. Напиши «начать», чтобы начать заново.', build_main_keyboard())
            return
        if text == 'нет':
            player['state'] = 'playing'
            save_players()
            text, keyboard = show_scene(user_id)
            send_message(vk, user_id, 'Сброс отменён.\n\n' + text, keyboard)
            return
        send_message(vk, user_id, 'Напиши «да» или «нет».')
        return

    if player['state'] == 'finished':
        send_message(vk, user_id, 'Ты уже закончил этот день. Напиши «сброс», чтобы начать заново.')
        return

    scene_code = player['current_scene']
    if scene_code not in SCENES:
        send_message(vk, user_id, 'Сцена не найдена. Напиши «сброс».')
        return

    available = get_available_actions(player)
    if available == []:
        send_message(vk, user_id, 'Действий больше нет. Напиши «сброс».')
        return

    target_scene = None
    chosen_action = None

    if payload is not None:
        try:
            payload_data = json.loads(payload)
            action_code = payload_data.get('action')
        except json.JSONDecodeError:
            action_code = None
        for label, target, pl in available:
            if pl.get('action') == action_code:
                target_scene = target
                chosen_action = action_code
                break
    else:
        for label, target, pl in available:
            if label.lower() == text:
                target_scene = target
                chosen_action = pl.get('action')
                break

    if target_scene is None:
        send_message(vk, user_id, 'Такого действия нет. Вот что можно сделать:\n' + ', '.join([a[0] for a in available]))
        return

    if chosen_action in ITEMS:
        item = ITEMS[chosen_action]
        if item not in player['inventory']:
            player['inventory'].append(item)
    if chosen_action in POINTS:
        player['points'] += POINTS[chosen_action]

    player['actions_done'] += 1
    player['current_scene'] = target_scene
    save_players()

    description, keyboard = show_scene(user_id)

    if player['actions_done'] >= ACTIONS_PER_DAY:
        night_text = (
            '\n\nСолнце садится за горизонт. Небо становится оранжевым, потом фиолетовым. '
            'Ты стоишь на холме и смотришь, как мир погружается в темноту. '
            'Где-то вдалеке слышны звуки мобов, но ты в безопасности. '
            'Приятно поиграли. Зайдём завтра в этот мир.'
        )
        player['state'] = 'finished'
        player['current_scene'] = 'ending'
        save_players()
        send_message(vk, user_id, description + night_text, None)
        return

    send_message(vk, user_id, description, keyboard)


def main():
    load_players()
    vk_session = VkApi(token=VK_TOKEN)
    vk = vk_session.get_api()
    longpoll = VkLongPoll(vk_session, group_id=GROUP_ID)

    print('Бот запущен')

    for event in longpoll.listen():
        if event.type == VkEventType.MESSAGE_NEW and event.to_me:
            payload = None
            try:
                payload = event.payload
            except AttributeError:
                payload = None
            process_message(vk, event.user_id, event.text, payload)


if __name__ == '__main__':
    main()