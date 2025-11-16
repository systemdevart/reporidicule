import re
import argparse
import json
import pathlib
import datetime as dt
import collections
import statistics
import logging
import tempfile
from urllib.parse import urlparse
from typing import Dict, List, Tuple, Union, Any

import git
import emoji
from reporidicule.reporter import HumorousReporter


logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("RepoRidicule")


class RepoRidicule:
    """Analyze Git repositories for humorous and insightful statistics."""

    def __init__(
        self,
        repo_path: Union[str, pathlib.Path] = "/home/literategoggles/data/share/v2v",
    ):
        self._temp_dir = None
        self.repo_identifier = str(repo_path)
        self.repo, self.repo_path = self._load_repository(repo_path)

        self.ml_path = self.repo_path / "ml"
        self.frontend_path = self.repo_path / "web"
        self.backend_path = self.repo_path / "backend"

        logger.info("Counting total commits and unique contributors...")
        self.total_commits = sum(1 for _ in self.repo.iter_commits("--all"))

        # Count contributors by name only (without email)
        contributor_names = set()
        for commit in self.repo.iter_commits("--all"):
            contributor_names.add(commit.author.name)
        self.total_contributors = len(contributor_names)
        logger.info(
            f"Found {self.total_commits} commits from {self.total_contributors} contributors"
        )

    @staticmethod
    def _is_http_url(value: Union[str, pathlib.Path]) -> bool:
        """Return True when the provided repository reference is an HTTP(S) URL."""

        if not isinstance(value, str):
            return False

        parsed = urlparse(value)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)

    def _load_repository(
        self, repo_reference: Union[str, pathlib.Path]
    ) -> Tuple[git.Repo, pathlib.Path]:
        """Open a local path or clone when the reference is a URL."""

        if self._is_http_url(repo_reference):
            self._temp_dir = tempfile.TemporaryDirectory()
            clone_root = pathlib.Path(self._temp_dir.name)
            clone_path = clone_root / "repo"
            logger.info(
                "Cloning repository from %s into temporary directory %s",
                repo_reference,
                clone_path,
            )
            repo = git.Repo.clone_from(repo_reference, clone_path)
            self.repo_identifier = repo_reference
            return repo, clone_path

        repo_path = pathlib.Path(repo_reference).expanduser().resolve()
        if not repo_path.exists():
            raise FileNotFoundError(f"Repository path '{repo_path}' does not exist")

        repo = git.Repo(repo_path)
        self.repo_identifier = str(repo_path)
        return repo, repo_path

    def weekend_warriors(self) -> Dict[str, Any]:
        """Calculate percentage of commits made on weekends and who makes them.

        Returns:
            Dictionary with weekend commits, total commits, percentage and top contributors
        """
        logger.info("Running weekend warriors analysis...")
        weekend_authors = collections.Counter()
        weekend_commits = 0

        for c in self.repo.iter_commits("--all"):
            commit_date = dt.datetime.fromtimestamp(c.committed_date)
            if commit_date.weekday() >= 5:  # Saturday (5) or Sunday (6)
                weekend_commits += 1
                # Only use name without email
                author_name = c.author.name
                weekend_authors[author_name] += 1

        top_warriors = weekend_authors.most_common(5)

        return {
            "weekend_commits": weekend_commits,
            "total_commits": self.total_commits,
            "percentage": (
                weekend_commits / self.total_commits if self.total_commits > 0 else 0
            ),
            "top_warriors": top_warriors,
        }

    def coffee_oclock(self) -> Dict[str, Union[int, float]]:
        """Determine hour of day with the highest commit frequency.

        Returns:
            Dictionary with peak hour and commit count
        """
        logger.info("Running coffee o'clock analysis...")
        hours = collections.Counter(
            dt.datetime.fromtimestamp(c.committed_date).hour
            for c in self.repo.iter_commits("--all")
        )

        if not hours:
            return {"peak_hour": None, "commit_count": 0}

        most_common = hours.most_common(1)[0]
        return {"peak_hour": most_common[0], "commit_count": most_common[1]}

    def bus_factor(self) -> Dict[str, Any]:
        """Calculate how many contributors represent 50% of commits and list them.

        Returns:
            Dictionary with bus factor, contributor details and list of critical contributors
        """
        logger.info("Running bus factor analysis...")
        author_counts = collections.Counter()
        for c in self.repo.iter_commits("--all"):
            # Only use name without email
            author_name = c.author.name
            author_counts[author_name] += 1

        total_commits = sum(author_counts.values())
        running_sum = 0
        bus_factor = 0
        critical_contributors = []

        for i, (author, num) in enumerate(author_counts.most_common(), start=1):
            running_sum += num
            critical_contributors.append(
                {
                    "name": author,
                    "commits": num,
                    "percentage": num / total_commits * 100 if total_commits > 0 else 0,
                }
            )

            if running_sum >= total_commits / 2:
                bus_factor = i
                break

        return {
            "bus_factor": bus_factor,
            "total_contributors": self.total_contributors,
            "critical_contributors": critical_contributors[:bus_factor],
        }

    def todo_fixme_ratio(self) -> Dict[str, Union[int, float]]:
        """Calculate ratio of TODO to FIXME comments.

        Returns:
            Dictionary with TODO count, FIXME count, and ratio
        """
        logger.info("Running TODO-FIXME ratio analysis...")
        todo, fix = 0, 0
        for f in self.repo_path.rglob("*.*"):
            if f.suffix not in {".png", ".jpg", ".ico", ".git"}:
                try:
                    text = f.read_text(errors="ignore")
                    todo += len(re.findall(r"\bTODO\b", text))
                    fix += len(re.findall(r"\bFIXME\b", text))
                except (PermissionError, IsADirectoryError):
                    continue

        ratio = todo / fix if fix > 0 else float("inf")

        return {"todo_count": todo, "fixme_count": fix, "ratio": ratio}

    def code_distribution(self) -> Dict[str, Dict[str, Union[int, float]]]:
        """Calculate lines of code across ML, backend, and frontend.

        Returns:
            Dictionary with LOC counts and percentages by layer
        """
        logger.info("Running code distribution analysis...")
        layers = {
            "ml": self.ml_path,
            "backend": self.backend_path,
            "frontend": self.frontend_path,
        }

        loc = {k: 0 for k in layers}

        for layer, folder in layers.items():
            if not folder.exists():
                continue

            for f in folder.rglob("*.*"):
                if f.suffix in {
                    ".py",
                    ".js",
                    ".jsx",
                    ".ts",
                    ".tsx",
                    ".vue",
                    ".html",
                    ".scss",
                    ".css",
                }:
                    try:
                        loc[layer] += sum(1 for _ in f.open("r", errors="ignore"))
                    except (PermissionError, IsADirectoryError):
                        continue

        total = sum(loc.values())
        result = {}

        for layer, count in loc.items():
            result[layer] = {
                "lines": count,
                "percentage": count / total if total > 0 else 0,
            }

        result["total"] = total
        return result

    def emoji_leaderboard(self) -> Dict[str, Any]:
        """Find most common emojis used in commit messages and list those messages.

        Returns:
            Dictionary with emoji counts and messages containing them
        """
        logger.info("Running emoji leaderboard analysis...")
        emoji_counts = collections.Counter()
        emoji_messages = collections.defaultdict(list)

        for c in self.repo.iter_commits("--all"):
            emojis_in_msg = set()
            for char in c.message:
                if char in emoji.EMOJI_DATA:
                    emojis_in_msg.add(char)
                    emoji_counts[char] += 1

            for emoji_char in emojis_in_msg:
                # Store only first 100 chars of message to avoid massive reports
                truncated_msg = c.message[:100] + (
                    "..." if len(c.message) > 100 else ""
                )
                # Only use name without email
                author = c.author.name
                emoji_messages[emoji_char].append(
                    {
                        "message": truncated_msg,
                        "author": author,
                        "date": dt.datetime.fromtimestamp(c.committed_date).strftime(
                            "%Y-%m-%d"
                        ),
                    }
                )

        return {
            "emoji_counts": emoji_counts.most_common(10),
            # Return all messages, without limiting to 5 examples
            "emoji_messages": emoji_messages,
        }

    def churn_champions(self) -> List[Tuple[str, int]]:
        """Find files with highest net line additions minus deletions, excluding certain file types.

        Returns:
            List of tuples with (filename, net_change)
        """
        logger.info("Running churn champions analysis...")
        churn = collections.Counter()
        excluded_extensions = {".json", ".yaml", ".yml", ".svg", ".txt", ".ipynb"}

        for c in self.repo.iter_commits("--all"):
            for path, stats in c.stats.files.items():
                if not any(path.endswith(ext) for ext in excluded_extensions):
                    churn[path] += stats["insertions"] - stats["deletions"]

        return churn.most_common(10)

    def longest_lived_todo(self) -> Dict[str, Any]:
        """Find the oldest TODO comment still present in the codebase.

        Returns:
            Dictionary with date, file path, and actual TODO message
        """
        logger.info("Running longest-lived TODO analysis...")
        try:
            head = self.repo.commit("HEAD")
            oldest_todo = {"date": None, "file": None, "message": None}

            for c in reversed(list(self.repo.iter_commits())):  # oldest->newest
                for blob in c.tree.traverse():
                    if blob.type != "blob" or not blob.path.endswith(
                        (".py", ".js", ".ts")
                    ):
                        continue

                    try:
                        txt = blob.data_stream.read().decode("utf8", "ignore")
                        todo_matches = re.finditer(
                            r"(?:^|\s+)(?:#|//)?\s*TODO\s*:?\s*(.*?)(?:\n|$)", txt
                        )

                        for match in todo_matches:
                            todo_msg = match.group(1).strip()
                            if not todo_msg:
                                continue

                            # Check if it's still in the current version
                            try:
                                head_tree_blob = head.tree / blob.path
                                head_content = head_tree_blob.data_stream.read().decode(
                                    "utf8", "ignore"
                                )
                                if todo_msg in head_content:
                                    oldest_todo = {
                                        "date": c.committed_datetime.strftime(
                                            "%Y-%m-%d"
                                        ),
                                        "file": blob.path,
                                        "message": todo_msg[:200],
                                    }
                                    return oldest_todo
                            except KeyError:
                                pass
                    except Exception:
                        continue

            return oldest_todo
        except Exception as e:
            logger.error(f"Error in longest_lived_todo: {e}")
            return {"date": None, "file": None, "message": None}

    def commit_size_stats(self) -> Dict[str, float]:
        """Calculate statistics about commit sizes, ignoring unrealistically large commits.

        Returns:
            Dictionary with mean, median and standard deviation
        """
        logger.info("Running commit size statistics analysis...")
        sizes = [
            c.stats.total["lines"] for c in self.repo.iter_commits("--all")
        ]  # Include all branches

        if not sizes:
            return {"mean": 0, "median": 0, "stdev": 0}

        MAX_REASONABLE_COMMIT_SIZE = 10000
        filtered_sizes = [size for size in sizes if size <= MAX_REASONABLE_COMMIT_SIZE]

        if not filtered_sizes:
            return {"mean": 0, "median": 0, "stdev": 0}

        return {
            "mean": statistics.mean(filtered_sizes),
            "median": statistics.median(filtered_sizes),
            "stdev": statistics.stdev(filtered_sizes) if len(filtered_sizes) > 1 else 0,
        }

    def top_bigrams(self) -> List[Tuple[str, int]]:
        """Find most common word pairs in commit messages, ignoring certain patterns.

        Returns:
            List of tuples with (bigram, count)
        """
        logger.info("Running top bigrams analysis...")
        words = []
        for c in self.repo.iter_commits("--all"):
            msg = re.sub(r"[^\w ]", " ", c.message.lower())
            # Filter out any words containing 'xxx'
            filtered_words = [word for word in msg.split() if "xxx" not in word]
            words.extend(filtered_words)

        if len(words) < 2:
            return []

        bigrams = collections.Counter(f"{w1} {w2}" for w1, w2 in zip(words, words[1:]))

        ignored_patterns = [
            "co authored",
            "authored by",
            "by dkanatnikov",
            "merge branch",
            "sql add",
        ]
        for pattern in ignored_patterns:
            for key in list(bigrams.keys()):
                if pattern in key:
                    del bigrams[key]

        return bigrams.most_common(10)

    def file_extension_breakdown(self) -> List[Tuple[str, float]]:
        """Calculate percentage breakdown of file extensions in the repo.

        Returns:
            List of tuples with (extension, percentage)
        """
        logger.info("Running file extension breakdown analysis...")
        exts = collections.Counter(p.suffix for p in self.repo_path.rglob("*.*"))
        total = sum(exts.values())

        result = []
        for ext, n in exts.most_common():
            result.append((ext or "[none]", n / total if total > 0 else 0))

        return result

    def night_owl_index(self) -> Dict[str, Any]:
        """Calculate percentage of commits pushed between 1-4 AM and who makes them.

        Returns:
            Dictionary with percentage and list of night owl contributors
        """
        logger.info("Running night owl index analysis...")
        night_commits = 0
        night_owls = collections.Counter()

        for c in self.repo.iter_commits("--all"):
            dt_obj = dt.datetime.fromtimestamp(c.committed_date)

            if dt_obj.hour in range(1, 4):
                night_commits += 1
                # Only use name without email
                author_name = c.author.name
                night_owls[author_name] += 1

        night_owl_percentage = (
            (night_commits / self.total_commits * 100) if self.total_commits else 0
        )
        top_night_owls = night_owls.most_common(5)

        return {
            "percentage": night_owl_percentage,
            "night_owls": top_night_owls,
            "night_commits": night_commits,
            "total_commits": self.total_commits,
        }

    def print_statements_in_ml(self) -> int:
        """Count print statements in ML code.

        Returns:
            Number of print statements
        """
        logger.info("Running print statements in ML analysis...")
        if not self.ml_path.exists():
            return 0

        prod_prints = 0
        for py in self.ml_path.rglob("*.py"):
            try:
                for line in py.open("r", errors="ignore"):
                    if re.match(r"^\s*print\(", line):
                        prod_prints += 1
            except (PermissionError, IsADirectoryError):
                continue

        return prod_prints

    def indentation_civil_war(self) -> Dict[str, float]:
        """Compare average indentation in frontend JS/TS vs backend Python.

        Returns:
            Dictionary with average indentations
        """
        logger.info("Running indentation civil war analysis...")

        def avg_indent(files):
            indents = []
            for f in files:
                try:
                    for line in open(f, encoding="utf8", errors="ignore"):
                        m = re.match(r"^([ \t]+)", line)
                        if m:
                            indents.append(m.group(1).expandtabs().count(" "))
                except (PermissionError, IsADirectoryError):
                    continue
            return statistics.mean(indents) if indents else 0

        js_files = (
            list(self.frontend_path.rglob("*.[jt]s*"))
            if self.frontend_path.exists()
            else []
        )
        py_files = (
            list(self.backend_path.rglob("*.py")) if self.backend_path.exists() else []
        )

        return {"frontend": avg_indent(js_files), "backend": avg_indent(py_files)}

    def run_all_analyses(self) -> Dict[str, Any]:
        """Run all analyses and return results in a dictionary.

        Returns:
            Dictionary with results from all analyses
        """
        logger.info("Starting full repository analysis...")

        results = {
            "repo_path": self.repo_identifier,
            "total_commits": self.total_commits,
            "total_contributors": self.total_contributors,
            "weekend_warriors": self.weekend_warriors(),
            "coffee_oclock": self.coffee_oclock(),
            "bus_factor": self.bus_factor(),
            "todo_fixme_ratio": self.todo_fixme_ratio(),
            "code_distribution": self.code_distribution(),
            "emoji_leaderboard": self.emoji_leaderboard(),
            "churn_champions": self.churn_champions(),
            "longest_lived_todo": self.longest_lived_todo(),
            "commit_size_stats": self.commit_size_stats(),
            "top_bigrams": self.top_bigrams(),
            "file_extension_breakdown": self.file_extension_breakdown(),
            "night_owl_index": self.night_owl_index(),
            "print_statements_in_ml": self.print_statements_in_ml(),
            "indentation_civil_war": self.indentation_civil_war(),
        }

        logger.info("Repository analysis complete!")
        return results


def main():
    parser = argparse.ArgumentParser(
        description="RepoRidicule: Analyze git repos for funny stats"
    )
    parser.add_argument(
        "--repo",
        "-r",
        default="/home/literategoggles/data/share/v2v",
        help="Path or HTTP(S) URL to the git repository",
    )
    parser.add_argument("--output", "-o", help="Output JSON file for results")
    parser.add_argument(
        "--analysis", "-a", help="Specific analysis to run (default: all)"
    )
    parser.add_argument(
        "--markdown", "-m", action="store_true", help="Generate markdown report"
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Enable verbose logging"
    )

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger("RepoRidicule").setLevel(logging.DEBUG)

    logger.info(f"Analyzing repository at {args.repo}")
    analyzer = RepoRidicule(args.repo)

    if args.analysis:
        if args.analysis == "tabs_vs_spaces":
            logger.warning("The 'tabs_vs_spaces' analysis has been deprecated.")
            return

        if hasattr(analyzer, args.analysis):
            logger.info(f"Running single analysis: {args.analysis}")
            results = {args.analysis: getattr(analyzer, args.analysis)()}
            # Add repository metadata
            results["repo_path"] = analyzer.repo_identifier
            results["total_commits"] = analyzer.total_commits
            results["total_contributors"] = analyzer.total_contributors
        else:
            logger.error(f"Analysis method '{args.analysis}' not found")
            return
    else:
        results = analyzer.run_all_analyses()

    if args.output:
        logger.info(f"Writing results to {args.output}")
        with open(args.output, "w") as f:
            if args.output.endswith(".md") or args.markdown:
                reporter = HumorousReporter(results=results)
                f.write(reporter.generate_report())
            else:
                json.dump(results, f, indent=2, default=str)
    else:
        if args.markdown:
            reporter = HumorousReporter(results=results)
            print(reporter.generate_report())
        else:
            for name, data in results.items():
                if name in ["repo_path", "total_commits", "total_contributors"]:
                    continue
                print(f"\n=== {name} ===")
                if isinstance(data, dict):
                    for k, v in data.items():
                        print(f"  {k}: {v}")
                elif isinstance(data, list):
                    for item in data:
                        print(f"  {item}")
                else:
                    print(f"  {data}")


if __name__ == "__main__":
    main()
