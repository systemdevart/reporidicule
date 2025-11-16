"""Humorous reporting module for RepoRidicule."""

import datetime as dt
import logging

logger = logging.getLogger("RepoRidicule")


class HumorousReporter:
    """Format RepoRidicule analysis results as humorous Markdown reports."""

    def __init__(self, results=None, analyzer=None):
        """Initialize with either analysis results or a RepoRidicule instance.

        Args:
            results: Dictionary of analysis results
            analyzer: RepoRidicule instance to run analyses on
        """
        logger.info("Initializing humorous reporter")
        if results:
            self.results = results
        elif analyzer:
            self.results = analyzer.run_all_analyses()
        else:
            raise ValueError("Either results or analyzer must be provided")

    def report_weekend_warriors(self) -> str:
        """Format weekend warriors analysis as Markdown."""
        logger.info("Generating weekend warriors report")
        data = self.results.get("weekend_warriors", {})

        if not data:
            return "## Weekend Warriors\n\nNo commit data available! Does anyone work here?\n"

        weekend = data.get("weekend_commits", 0)
        total = data.get("total_commits", 0) or self.results.get("total_commits", 0)
        percentage = data.get("percentage", 0) * 100
        top_warriors = data.get("top_warriors", [])

        warriors_list = ""
        if top_warriors:
            warriors_list = "\n### Top Weekend Warriors\n\n"
            for i, (author, count) in enumerate(top_warriors, 1):
                pct = (count / weekend * 100) if weekend > 0 else 0
                warriors_list += f"{i}. **{author}** - {count} commits ({pct:.1f}% of weekend work)\n"

        if percentage < 5:
            opinion = "This team knows how to maintain work-life balance!"
        elif percentage < 15:
            opinion = "Occasional weekend work, but mostly respectful of free time."
        elif percentage < 25:
            opinion = "Someone's putting in extra hours on the weekends."
        elif percentage < 40:
            opinion = (
                "Significant weekend work happening. Is the coffee machine on 24/7?"
            )
        else:
            opinion = "Is this a startup? Weekend commits galore! Work-life what?"

        return f"""## Weekend Warriors 

How much work happens on weekends:

* Weekend commits: **{weekend:,}** ({percentage:.1f}%)
* Weekday commits: **{total-weekend:,}** ({100-percentage:.1f}%)
* Total commits: **{total:,}**

**Verdict**: {opinion}
{warriors_list}
"""

    def report_coffee_oclock(self) -> str:
        """Format coffee o'clock analysis as Markdown."""
        logger.info("Generating coffee o'clock report")
        data = self.results.get("coffee_oclock", {})

        if not data or data.get("peak_hour") is None:
            return "## Coffee O'Clock\n\nNo commit timing data available! Are the clocks broken?\n"

        hour = data.get("peak_hour", 0)
        count = data.get("commit_count", 0)

        time_desc = f"{hour:02d}:00-{hour+1:02d}:00"

        if hour < 5:
            time_opinion = "Night owls abound! Who needs sleep when you have code?"
        elif hour < 8:
            time_opinion = "Early birds catching the commits!"
        elif hour < 11:
            time_opinion = "Morning productivity at its finest."
        elif hour < 13:
            time_opinion = "Pre-lunch coding rush - gotta commit before the food coma!"
        elif hour < 16:
            time_opinion = "Post-lunch productivity (or lack thereof?)."
        elif hour < 19:
            time_opinion = "Evening commits before heading home."
        elif hour < 22:
            time_opinion = "After-dinner coding sessions. Dedication!"
        else:
            time_opinion = "Midnight oil burners! The code never sleeps."

        return f"""## Coffee O'Clock

The hour with the most commit activity:

* Peak hour: **{time_desc}** with **{count:,}** commits
  
**Verdict**: {time_opinion}
"""

    def report_bus_factor(self) -> str:
        """Format bus factor analysis as Markdown."""
        logger.info("Generating bus factor report")
        data = self.results.get("bus_factor", {})

        if not data:
            return (
                "## Bus Factor\n\nNo contributor data available! Ghost-written code?\n"
            )

        factor = data.get("bus_factor", 0)
        total = data.get("total_contributors", 0) or self.results.get(
            "total_contributors", 0
        )
        critical_contributors = data.get("critical_contributors", [])

        contributor_list = ""
        if critical_contributors:
            contributor_list = "\n### Critical Contributors\n\n"
            contributor_list += "These contributors make up 50% of all commits:\n\n"
            for i, contributor in enumerate(critical_contributors, 1):
                contributor_list += (
                    f"{i}. **{contributor['name']}** - {contributor['commits']} commits "
                    f"({contributor['percentage']:.1f}% of total)\n"
                )

        if factor == 0:
            opinion = "No one is essential? How is that possible?"
        elif factor == 1:
            opinion = "DANGER! One person holds all the keys to the kingdom!"
        elif factor <= 2:
            opinion = "High risk! Too few people know how this works."
        elif factor <= 4:
            opinion = "Moderate risk. Could use more knowledge sharing."
        elif factor <= total / 2:
            opinion = "Decent distribution of knowledge."
        else:
            opinion = "Excellent! Knowledge is well-distributed among the team."

        return f"""## Bus Factor

How many contributors would need to be hit by a bus before the project is in trouble:

* Bus factor: **{factor}** contributors
* Total contributors: **{total}**

**Verdict**: {opinion}
{contributor_list}
"""

    def report_todo_fixme_ratio(self) -> str:
        """Format TODO to FIXME ratio analysis as Markdown."""
        logger.info("Generating TODO/FIXME ratio report")
        data = self.results.get("todo_fixme_ratio", {})

        if not data:
            return "## TODOs vs FIXMEs\n\nNo comment data available! Perfect code or no comments?\n"

        todos = data.get("todo_count", 0)
        fixmes = data.get("fixme_count", 0)
        ratio = data.get("ratio", float("inf"))

        ratio_display = ratio if ratio != float("inf") else "∞"

        if todos == 0 and fixmes == 0:
            opinion = "No TODOs or FIXMEs! Either the code is perfect, or nobody's documenting issues."
        elif fixmes == 0:
            opinion = "All aspirational TODOs, no critical FIXMEs. Optimism reigns!"
        elif todos == 0:
            opinion = "Only FIXMEs and no TODOs. Something's on fire!"
        elif ratio > 10:
            opinion = "Tons of TODOs but few FIXMEs. Planning over fixing!"
        elif ratio > 5:
            opinion = "Many future plans, with a few critical issues to address."
        elif ratio > 2:
            opinion = "Balanced approach to future work and current issues."
        elif ratio > 0.5:
            opinion = (
                "More critical issues than future plans. Time to focus on stability?"
            )
        else:
            opinion = "FIXMEs dominate! All hands on deck to fix critical issues!"

        return f"""## TODOs vs FIXMEs

The balance between aspirational future work and critical fixes:

* TODO comments: **{todos:,}**
* FIXME comments: **{fixmes:,}**
* Ratio: **{ratio_display}** TODOs per FIXME

**Verdict**: {opinion}
"""

    def report_code_distribution(self) -> str:
        """Format code distribution analysis as Markdown."""
        logger.info("Generating code distribution report")
        data = self.results.get("code_distribution", {})

        if not data:
            return "## Code Distribution\n\nNo code distribution data available!\n"

        total = data.get("total", 0)
        if total == 0:
            return "## Code Distribution\n\nNo lines of code found! Is this an empty repo?\n"

        ml_lines = data.get("ml", {}).get("lines", 0)
        ml_pct = data.get("ml", {}).get("percentage", 0) * 100

        backend_lines = data.get("backend", {}).get("lines", 0)
        backend_pct = data.get("backend", {}).get("percentage", 0) * 100

        frontend_lines = data.get("frontend", {}).get("lines", 0)
        frontend_pct = data.get("frontend", {}).get("percentage", 0) * 100

        max_pct = max(ml_pct, backend_pct, frontend_pct)
        if max_pct == ml_pct:
            focus = "ML-heavy project! Data scientists rule this codebase."
        elif max_pct == backend_pct:
            focus = "Backend-focused project. Server-side logic dominates."
        elif max_pct == frontend_pct:
            focus = "Frontend-centric project. All about that user experience!"
        else:
            focus = "Balanced project across layers. Full-stack harmony!"

        return f"""## Code Distribution

How the codebase is split between different layers:

* ML code: **{ml_lines:,}** lines ({ml_pct:.1f}%)
* Backend code: **{backend_lines:,}** lines ({backend_pct:.1f}%)
* Frontend code: **{frontend_lines:,}** lines ({frontend_pct:.1f}%)
* Total: **{total:,}** lines

**Verdict**: {focus}
"""

    def report_emoji_leaderboard(self) -> str:
        """Format emoji leaderboard analysis as Markdown."""
        logger.info("Generating emoji leaderboard report")
        data = self.results.get("emoji_leaderboard", {})
        emoji_counts = data.get("emoji_counts", [])
        emoji_messages = data.get("emoji_messages", {})

        if not emoji_counts:
            return "## Emoji Leaderboard\n\nNo emojis found in commit messages. Such serious business!\n"

        emoji_list = "\n".join(
            [
                f"* {emoji} - **{count}** occurrences"
                for emoji, count in emoji_counts[:5]
            ]
        )

        winner = emoji_counts[0][0] if emoji_counts else "🤷"

        emoji_personalities = {
            "👍": "Approval culture! Everyone's giving thumbs up.",
            "🔥": "This codebase is on fire! (In a good way... right?)",
            "✨": "Sparkly code! Someone loves making things pretty.",
            "🐛": "Lots of bug fixes happening. Exterminator team at work!",
            "🚀": "To infinity and beyond! Fast-moving project here.",
            "💩": "Well... at least they're honest about code quality?",
            "😂": "Everyone's having a good laugh. Fun workplace!",
            "❤️": "Love is in the air! Or at least in the commits.",
            "⚡": "Fast and electrifying development here!",
            "🎉": "Celebration central! Many milestones reached.",
        }

        opinion = emoji_personalities.get(winner, f"The {winner} emoji dominates here!")

        # Add ALL emoji messages for each emoji
        messages_by_emoji = ""
        if emoji_messages:
            for emoji_char, count in emoji_counts:
                if emoji_char in emoji_messages and emoji_messages[emoji_char]:
                    messages_by_emoji += f"\n### {emoji_char} Commit Messages\n\n"
                    for msg_data in emoji_messages[emoji_char]:
                        messages_by_emoji += f"* \"{msg_data['message']}\" - {msg_data['author']} on {msg_data['date']}\n"

        return f"""## Emoji Leaderboard

Top emojis used in commit messages:

{emoji_list}

**Verdict**: {opinion}
{messages_by_emoji}
"""

    def report_churn_champions(self) -> str:
        """Format churn champions analysis as Markdown."""
        logger.info("Generating churn champions report")
        data = self.results.get("churn_champions", [])

        if not data:
            return (
                "## Churn Champions\n\nNo file churn data available. Static codebase?\n"
            )

        file_list = "\n".join(
            [f"* `{file}` - **{net_change:+,}** lines" for file, net_change in data[:5]]
        )

        max_churn_file, max_churn = data[0] if data else ("none", 0)
        max_file_short = (
            max_churn_file.split("/")[-1] if "/" in max_churn_file else max_churn_file
        )

        if max_churn > 1000:
            opinion = (
                f"Whoa! `{max_file_short}` is growing like a weed! Someone's been busy."
            )
        elif max_churn > 500:
            opinion = f"`{max_file_short}` is getting substantial additions. Feature creep or proper growth?"
        elif max_churn > 100:
            opinion = f"Moderate growth in `{max_file_short}`. Steady progress!"
        elif max_churn > 0:
            opinion = f"Small but positive changes to `{max_file_short}`."
        elif max_churn == 0:
            opinion = "Perfect balance of additions and deletions. Zen coding!"
        else:
            opinion = (
                f"`{max_file_short}` is shrinking! Refactoring or feature removal?"
            )

        note = "\n**Note**: JSON, YAML, SVG, and YML files are excluded from this analysis."
        clarification = "\n**Note**: Numbers represent net line changes (additions minus deletions) over the project history."

        return f"""## Churn Champions

Files with the most net line changes:

{file_list}

**Verdict**: {opinion}{note}{clarification}
"""

    def report_longest_lived_todo(self) -> str:
        """Format longest lived TODO analysis as Markdown."""
        logger.info("Generating longest-lived TODO report")
        data = self.results.get("longest_lived_todo", {})

        if not data or not data.get("date"):
            return "## Longest-Lived TODO\n\nNo long-standing TODOs found. Efficient team or no documentation?\n"

        date = data.get("date", "unknown")
        file = data.get("file", "unknown")
        file_short = file.split("/")[-1] if "/" in file else file
        todo_message = data.get("message", "")

        # Calculate approximate age in days
        try:
            todo_date = dt.datetime.strptime(date, "%Y-%m-%d")
            today = dt.datetime.now()
            age_days = (today - todo_date).days

            if age_days > 365 * 2:
                age_comment = f"This TODO is ancient - over {age_days//365} years old! Will anyone ever do it?"
            elif age_days > 365:
                age_comment = f"This TODO has celebrated its first birthday. Is it ever getting done?"
            elif age_days > 180:
                age_comment = (
                    "This TODO is over six months old. Slowly slipping into oblivion..."
                )
            elif age_days > 90:
                age_comment = "This TODO is getting pretty stale. Time to prioritize?"
            elif age_days > 30:
                age_comment = (
                    "This TODO has been around for over a month. Still on the radar?"
                )
            elif age_days > 14:
                age_comment = (
                    "A couple of weeks old - this TODO is starting to gather dust."
                )
            else:
                age_comment = "A relatively fresh TODO. There's still hope!"
        except Exception:
            age_comment = "Age unknown. Timeless TODO?"
            age_days = "?"

        message_block = (
            f"\n### The TODO Message\n\n> {todo_message}\n" if todo_message else ""
        )

        return f"""## Longest-Lived TODO

The oldest TODO comment still in the codebase:

* File: `{file_short}`
* Created: **{date}** (approximately {age_days} days ago)

**Verdict**: {age_comment}
{message_block}
"""

    def report_commit_size_stats(self) -> str:
        """Format commit size statistics as Markdown."""
        logger.info("Generating commit size statistics report")
        data = self.results.get("commit_size_stats", {})

        if not data:
            return "## Commit Size Stats\n\nNo commit size data available.\n"

        mean = data.get("mean", 0)
        median = data.get("median", 0)
        stdev = data.get("stdev", 0)

        if mean == 0 and median == 0:
            return (
                "## Commit Size Stats\n\nNo commits found or all commits are empty.\n"
            )

        if median < 5:
            size_opinion = "Micro-commits galore! Very atomic development style."
        elif median < 15:
            size_opinion = "Small, focused commits. Good development practices!"
        elif median < 50:
            size_opinion = "Medium-sized commits. Reasonable chunks of work."
        elif median < 100:
            size_opinion = "Larger commits. Features are added in big chunks."
        elif median < 200:
            size_opinion = "Very large commits. Consider breaking these down!"
        else:
            size_opinion = (
                "Massive commits! Someone's saving up changes for a rainy day."
            )

        skew_level = (mean - median) / (median if median > 0 else 1)

        if skew_level > 2:
            skew_opinion = "High positive skew! A few enormous commits are dragging up the average."
        elif skew_level > 0.5:
            skew_opinion = (
                "Some outlier large commits exist among otherwise reasonable sizes."
            )
        elif skew_level > 0.1:
            skew_opinion = "Slight positive skew, generally consistent commit sizes."
        elif skew_level > -0.1:
            skew_opinion = "Very consistent commit sizing practices. Disciplined team!"
        else:
            skew_opinion = "Unusual negative skew. Lots of tiny commits with occasional medium ones?"

        return f"""## Commit Size Stats

Statistical analysis of commit sizes:

* Mean: **{mean:.1f}** lines
* Median: **{median:.1f}** lines
* Standard Deviation: **{stdev:.1f}** lines

**Verdict**: {size_opinion} {skew_opinion}
"""

    def report_top_bigrams(self) -> str:
        """Format top bigrams analysis as Markdown."""
        logger.info("Generating top bigrams report")
        data = self.results.get("top_bigrams", [])

        if not data:
            return "## Top Bigrams\n\nNo common word pairs found in commit messages.\n"

        bigram_list = "\n".join(
            [f'* "{bigram}" - **{count}** occurrences' for bigram, count in data[:5]]
        )

        common_prefixes = [
            "added",
            "fixed",
            "updated",
            "removed",
            "implemented",
            "feat",
            "fix",
            "chore",
        ]
        has_common_prefix = (
            any(data[0][0].startswith(prefix) for prefix in common_prefixes)
            if data
            else False
        )

        if has_common_prefix:
            opinion = "Conventional commit style detected! Structured and organized."
        else:
            opinion = "Unique commit message style. Creative descriptions abound!"

        return f"""## Top Bigrams

Most common word pairs in commit messages (excluding any containing 'xxx'):

{bigram_list}

**Verdict**: {opinion}
"""

    def report_file_extension_breakdown(self) -> str:
        """Format file extension breakdown analysis as Markdown."""
        logger.info("Generating file extension breakdown report")
        data = self.results.get("file_extension_breakdown", [])

        if not data:
            return "## File Extension Breakdown\n\nNo file extension data available.\n"

        # Only show top 5 extensions
        ext_list = "\n".join(
            [f"* **{ext}** - {percentage*100:.1f}%" for ext, percentage in data[:5]]
        )

        top_ext = data[0][0] if data else "[none]"

        lang_opinions = {
            ".py": "Python dominates this codebase! 🐍",
            ".js": "JavaScript rules the roost here! 💛",
            ".ts": "TypeScript for the win! Type-safety first! 💙",
            ".java": "Java enterprise energy in this repo! ☕",
            ".cpp": "C++ performance obsession detected! ⚡",
            ".c": "C code here! Low-level enthusiasts! 🔧",
            ".go": "Go gophers at work in this codebase! 🐹",
            ".rb": "Ruby gems everywhere! 💎",
            ".php": "PHP powering this project! 🐘",
            ".rs": "Rust crustaceans writing memory-safe code! 🦀",
        }

        opinion = lang_opinions.get(
            top_ext, f"The {top_ext} extension dominates this codebase!"
        )

        return f"""## File Extension Breakdown

Most common file types in the repository:

{ext_list}

**Verdict**: {opinion}
"""

    def report_night_owl_index(self) -> str:
        """Format night owl index analysis as Markdown."""
        logger.info("Generating night owl index report")
        data = self.results.get("night_owl_index", {})
        percentage = data.get("percentage", 0)
        night_owls = data.get("night_owls", [])

        if percentage is None:
            return "## Night Owl Index\n\nNo commit time data available.\n"

        night_owl_list = ""
        if night_owls:
            night_owl_list = "\n### Who's Up Late?\n\n"
            night_commits = data.get("night_commits", 0)
            for i, (author, count) in enumerate(night_owls, 1):
                pct = (count / night_commits * 100) if night_commits > 0 else 0
                night_owl_list += f"{i}. **{author}** - {count} late-night commits ({pct:.1f}% of night work)\n"

        if percentage < 1:
            opinion = "No night coding here! Healthy work hours only."
        elif percentage < 5:
            opinion = "Occasional late night coding, but mostly standard hours."
        elif percentage < 10:
            opinion = "Some night owls in the team, burning the midnight oil."
        elif percentage < 20:
            opinion = (
                "Significant late-night coding happening! Coffee budget must be high."
            )
        else:
            opinion = "Extreme night owl behavior! Does anyone sleep around here?"

        return f"""## Night Owl Index

Percentage of commits made between 1-4 AM:

* Night commits: **{percentage:.1f}%**

**Verdict**: {opinion}
{night_owl_list}
"""

    def report_print_statements_in_ml(self) -> str:
        """Format print statements in ML analysis as Markdown."""
        logger.info("Generating print statements report")
        count = self.results.get("print_statements_in_ml", 0)

        if count is None:
            return "## Print Statements in ML Code\n\nNo ML code analyzed.\n"

        if count == 0:
            opinion = "No debug print statements! Clean ML code or proper logging?"
        elif count < 5:
            opinion = "Just a few print statements. Reasonable debugging."
        elif count < 15:
            opinion = "Several print statements detected. Development mode?"
        elif count < 30:
            opinion = "Many print statements! Someone's debugging heavily."
        else:
            opinion = (
                "Print statement overload! Consider using a proper logging framework."
            )

        return f"""## Print Statements in ML Code

Number of print() statements in machine learning code:

* Print statements: **{count}**

**Verdict**: {opinion}
"""

    def report_indentation_civil_war(self) -> str:
        """Format indentation civil war analysis as Markdown."""
        logger.info("Generating indentation civil war report")
        data = self.results.get("indentation_civil_war", {})

        if not data:
            return "## Indentation Civil War\n\nNo indentation data available.\n"

        frontend = data.get("frontend", 0)
        backend = data.get("backend", 0)

        if frontend == 0 and backend == 0:
            return "## Indentation Civil War\n\nNo indentation detected in frontend or backend code.\n"

        if abs(frontend - backend) < 0.5:
            opinion = "Perfect harmony between frontend and backend indentation! Consistent team."
        elif frontend > backend + 2:
            opinion = (
                "Frontend uses wider indentation. More breathing room in the UI code!"
            )
        elif backend > frontend + 2:
            opinion = "Backend uses wider indentation. Server-side code gets the royal space treatment!"
        else:
            opinion = "Slight differences, but generally consistent indentation across the stack."

        return f"""## Indentation Civil War

Average indentation depth comparison:

* Frontend (JS/TS): **{frontend:.1f}** spaces
* Backend (Python): **{backend:.1f}** spaces
* Difference: **{abs(frontend-backend):.1f}** spaces

**Verdict**: {opinion}
"""

    def generate_report(self) -> str:
        """Generate a full Markdown report with all analyses."""
        logger.info("Generating complete markdown report")
        repo_path = self.results.get("repo_path", "Unknown Repo")
        total_commits = self.results.get("total_commits", 0)
        contributors = self.results.get("total_contributors", 0)

        sections = [
            f"# Git Repository Analysis\n",
            "## Quick Stats\n",
            f"* Repository: **{repo_path}**\n",
            f"* Total commits: **{total_commits:,}**\n",
            f"* Contributors: **{contributors}**\n",
            self.report_weekend_warriors(),
            self.report_coffee_oclock(),
            self.report_bus_factor(),
            self.report_todo_fixme_ratio(),
            self.report_code_distribution(),
            self.report_emoji_leaderboard(),
            self.report_churn_champions(),
            self.report_longest_lived_todo(),
            self.report_commit_size_stats(),
            self.report_top_bigrams(),
            self.report_file_extension_breakdown(),
            self.report_night_owl_index(),
            self.report_print_statements_in_ml(),
            self.report_indentation_civil_war(),
            "\n## Conclusion\n\n",
            "This repository analysis was generated with RepoRidicule - analyzing git repositories for humorous insights and stats.",
            "\n\n_Remember, these stats are meant to be fun! Don't take them too seriously_ 😉",
        ]

        return "\n".join(sections)
