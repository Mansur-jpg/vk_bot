import json
import random
from vk_api import VkApi
from vk_api.longpoll import VkLongPoll, VkEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from PERSONAL_DATA import VK_TOKEN, GROUP_ID

players = {}
current_keyboard = {}

SCENES = {
    'start': {
        'text': 'Ты стоишь на развилке в тёмном лесу. Тропа уходит вправо, к реке, и влево, в чащу. Где-то вдалеке слышен шум воды. Нужно решить, куда идти.',
        'actions': [
            ('Пойти к реке', 'river', {'action': 'go_river'}),
            ('Пойти в чащу', 'forest', {'action': 'go_forest'}),
        ]
    },
    'river': {
        'text': 'Ты выходишь к широкой реке. Мост выглядит старым, но перейти можно. На берегу лежит ржавый ключ. Если поискать обход, можно потратить время, но найти что-то полезное.',
        'actions': [
            ('Перейти мост', 'crossing', {'action': 'cross_bridge'}),
            ('Искать обход', 'detour', {'action': 'find_detour'}),
            ('Подобрать ключ', 'river_key', {'action': 'take_key'}),
        ]
    },
    'forest': {
        'text': 'В чаще темно, но ты замечаешь сундук под старым дубом. Он заперт. Рядом валяется палка. Можно попробовать открыть сундук или обойти его и идти дальше.',
        'actions': [
            ('Открыть сундук', 'chest', {'action': 'open_chest'}),
            ('Обойти сундук', 'past_chest', {'action': 'pass_chest'}),
        ]
    },
    'crossing': {
        'text': 'Ты переходишь мост. На другой стороне — поляна с высоким камнем. На камне высечены странные символы. Похоже, это конец пути.',
        'actions': [
            ('Осмотреть камень', 'ending', {'action': 'inspect_stone'}),
        ]
    },
    'detour': {
        'text': 'Ты долго петляешь по берегу и находишь брод. Перейдя реку, ты выходишь на ту же поляну с камнем. Ты потратил время, но дошёл.',
        'actions': [
            ('Осмотреть камень', 'ending', {'action': 'inspect_stone'}),
        ]
    },
    'river_key': {
        'text': 'Ты подбираешь ключ. Он холодный и тяжёлый. Теперь у тебя есть ключ. Можно вернуться к мосту или поискать обход.',
        'actions': [
            ('Перейти мост', 'crossing', {'action': 'cross_bridge'}),
            ('Искать обход', 'detour', {'action': 'find_detour'}),
        ]
    },
    'chest': {
        'text': 'Ты пытаешься открыть сундук палкой. Крышка поддаётся, внутри — старый компас. Он указывает не на север, а куда-то в сторону реки. Возможно, это подсказка.',
        'actions': [
            ('Идти к реке', 'river', {'action': 'go_river'}),
        ]
    },
    'past_chest': {
        'text': 'Ты обходишь сундук и выходишь к реке. Мост всё ещё на месте. Теперь у тебя есть выбор: перейти или искать обход.',
        'actions': [
            ('Перейти мост', 'crossing', {'action': 'cross_bridge'}),
            ('Искать обход', 'detour', {'action': 'find_detour'}),
        ]
    },
    'ending': {
        'text': 'Ты осматриваешь камень. Символы складываются в карту. Ты понимаешь, что это место — не конец, а начало чего-то большего. Но на сегодня приключение закончено.',
        'actions': []
    }
}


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


def create_player(user_id, name):
    players[user_id] = {
        'user_name': name,
        'state': 'playing',
        'current_scene': 'start',
        'inventory': [],
        'points': 0,
    }
    save_players()


def show_scene(user_id):
    player = get_player(user_id)
    if player is None:
        return 'Сначала напиши «начать».'

    scene_code = player['current_scene']
    if scene_code not in SCENES:
        return 'Сцена не найдена. Напиши «сброс» и начни заново.'

    scene = SCENES[scene_code]
    text = scene['text']

    if player['inventory'] != []:
        text += '\n\nИнвентарь: ' + ', '.join(player['inventory'])
    if player['points'] != 0:
        text += '\nОчки: ' + str(player['points'])

    keyboard = build_scene_keyboard(scene_code, scene['actions'])
    return text, keyboard


def build_scene_keyboard(scene_code, actions):
    keyboard = VkKeyboard(inline=True)
    for i, (label, target, payload) in enumerate(actions):
        if i > 0 and i % 3 == 0:
            keyboard.add_line()
        keyboard.add_button(label, color=VkKeyboardColor.PRIMARY, payload=payload)
    return keyboard.get_keyboard()


def build_main_keyboard():
    keyboard = VkKeyboard(one_time=False)
    keyboard.add_button('Начать', color=VkKeyboardColor.POSITIVE)
    keyboard.add_button('Статус', color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    keyboard.add_button('Помощь', color=VkKeyboardColor.SECONDARY)
    keyboard.add_button('Выход', color=VkKeyboardColor.NEGATIVE)
    return keyboard.get_keyboard()


def send_message(vk, peer_id, text, keyboard=None):
    vk.messages.send(
        peer_id=peer_id,
        message=text,
        keyboard=keyboard,
        random_id=random.randint(1, 10**9)
    )


def process_message(vk, user_id, text, payload=None):
    text = text.lower().strip()
    player = get_player(user_id)

    if text == 'помощь':
        send_message(vk, user_id,
            'Это текстовый квест. Ты проходишь сцены, делаешь выбор, собираешь предметы и очки.\n\n'
            'Команды:\n'
            'начать — начать или продолжить игру\n'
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
            'Инвентарь: ' + inv)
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
        text, keyboard = show_scene(user_id)
        send_message(vk, user_id, text, keyboard)
        return

    if player is None:
        send_message(vk, user_id, 'Напиши «начать», чтобы начать игру.', build_main_keyboard())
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

    scene_code = player['current_scene']
    if scene_code not in SCENES:
        send_message(vk, user_id, 'Сцена не найдена. Напиши «сброс».')
        return

    scene = SCENES[scene_code]
    if scene['actions'] == []:
        send_message(vk, user_id, 'Это финал. Напиши «сброс», чтобы начать заново.')
        return

    target_scene = None
    chosen_action = None

    if payload is not None:
        try:
            payload_data = json.loads(payload)
            action_code = payload_data.get('action')
        except json.JSONDecodeError:
            action_code = None
        for label, target, pl in scene['actions']:
            if pl.get('action') == action_code:
                target_scene = target
                chosen_action = label
                break
    else:
        for label, target, pl in scene['actions']:
            if label.lower() == text:
                target_scene = target
                chosen_action = label
                break

    if target_scene is None:
        send_message(vk, user_id, 'Такого действия нет. Вот что можно сделать:\n' + ', '.join([a[0] for a in scene['actions']]))
        return

    if chosen_action == 'Подобрать ключ':
        if 'ключ' not in player['inventory']:
            player['inventory'].append('ключ')
            player['points'] += 5
    if chosen_action == 'Открыть сундук':
        if 'компас' not in player['inventory']:
            player['inventory'].append('компас')
            player['points'] += 10
    if chosen_action == 'Осмотреть камень':
        if player['points'] > 0:
            player['points'] += 20
    if chosen_action == 'Искать обход':
        player['points'] -= 5

    player['current_scene'] = target_scene
    save_players()

    text, keyboard = show_scene(user_id)
    send_message(vk, user_id, text, keyboard)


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