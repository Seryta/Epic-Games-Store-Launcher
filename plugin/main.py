import webbrowser
from pathlib import Path
from flox import Flox, ICON_WARNING
from flox.string_matcher import string_matcher

import egs


class EpicGamesStoreLauncher(Flox):

    def query(self, query):
        try:
            games = egs.get_games()
            seen_paths = set()
            seen_ids = set()
            show_on_empty_query = self.settings.get('show_on_empty_query', True)
            score_threshold = int(self.settings.get('score_threshold', 10))
            for game in games:
                if game.b_is_incomplete_install:
                    continue

                unique_id = (game.catalog_namespace, game.catalog_item_id, game.app_name)
                if unique_id in seen_ids:
                    continue
                seen_ids.add(unique_id)

                exe_path = game.full_exe_path()
                path_key = str(exe_path).lower()
                if path_key in seen_paths:
                    continue
                seen_paths.add(path_key)

                match_data = string_matcher(query, game.display_name) if query else None
                score = match_data.score if match_data else (100 if show_on_empty_query else 0)

                if query and score < score_threshold:
                    continue
                if not query and not show_on_empty_query:
                    continue

                icon_path = exe_path if exe_path.exists() and exe_path.suffix.lower() == '.exe' else Path(__file__).resolve().parents[1].joinpath('icon.png')

                self.add_item(
                    title=game.display_name,
                    subtitle=str(exe_path),
                    icon=str(icon_path),
                    method=self.launch,
                    parameters=[game.catalog_namespace, game.catalog_item_id, game.app_name],
                    score=int(score)
                )
        except (FileNotFoundError):
            self.add_item(
                title='Unable to locate Epic Games Launcher',
                icon=ICON_WARNING
            )

    def context_menu(self, data):
        pass

    def launch(self, namespace, catalog_id, app_name):
        uri = f'com.epicgames.launcher://apps/{namespace}%3A{catalog_id}%3A{app_name}?action=launch&silent=true'
        webbrowser.open(uri)


if __name__ == "__main__":
    EpicGamesStoreLauncher()
