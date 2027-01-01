<!-- tabs:start -->
<p align="center">
  <a href="../README.md"><img src="../assets/tabs/home.svg" width="86" height="34" alt="Главная"></a>
  <a href="team.md"><img src="../assets/tabs/team.svg" width="90" height="34" alt="Команда"></a>
  <a href="../projects/README.md"><img src="../assets/tabs/projects.svg" width="92" height="34" alt="Проекты"></a>
  <a href="../knowledge/README.md"><img src="../assets/tabs/knowledge-active.svg" width="116" height="34" alt="База знаний (текущий раздел)"></a>
  <a href="workflow.md"><img src="../assets/tabs/workflow.svg" width="104" height="34" alt="Регламент"></a>
  <a href="roadmap.md"><img src="../assets/tabs/roadmap.svg" width="134" height="34" alt="План развития"></a>
</p>
<!-- tabs:end -->

# Хранение и восстановление

Локальная копия содержит рабочие файлы и историю коммитов. GitHub хранит отправленные ветки. Локальный коммит ещё не обеспечивает восстановление после потери диска.

## Перед отправкой

1. Проверь адрес `origin`, видимость репозитория и доступный круг читателей. Пока репозиторий открыт, публикуй только одобренные общедоступные материалы. Последующий перевод в приватный режим не отзывает ранее полученные копии.
2. Обнови сведения о ветках командой `git fetch origin`. Изучи `git status -sb` и расхождения. Сохрани локальную работу перед объединением изменений.
3. Добавь только нужные файлы. Проверь `git diff --cached` и `git diff --cached --check`. Исключи секреты, личные переписки и закрытые материалы игр.
4. После коммита и разрешённой отправки сравни локальный идентификатор коммита с результатом `git ls-remote origin refs/heads/develop` для рабочей ветки. Для стабильной версии аналогично проверь `main`.

## После переустановки Windows

Установи Git и Codex, восстанови доступ к GitHub и клонируй репозиторий в свободную папку.

```powershell
git clone https://github.com/gartonot/gartonot-games.git
Set-Location gartonot-games
git branch -a
git switch develop
git status -sb
```

Открой папку в Codex и сверь состав с [реестром](team.md). На первом этапе так восстанавливается документация. Установщик и автоматическое подключение профилей запланированы отдельно.

Папка `local/` исключена из Git. Её содержимое при необходимости сохраняют отдельно в защищённой резервной копии. Игровые репозитории и сохранения также восстанавливаются отдельно.
