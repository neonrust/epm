# Overview

Python-based command-line tool. It uses subcommands (no leading dash)
for user operations. Some subcommands might have so-called options
(those have leading dash).  All source is in `episode_manager`
subdirectory. All dependencies are optional: orjson and zstd.

# Coding style

- Use type hints. The newer, lowercase variant.

- Long lines (> 100 to 150, perhaps) are not to be shunned. If
  wrapping is considered necessary, function declarations and
  invocations should be broken to one argument per line.  If list/dict
  comprehensions needs to be split, it should be into to 2(3) lines:
  emitted value, loop declaration and lastly, the filter (if).

- Comments preferrably on their own line, before the statment they're
  commenting on, all lower case.

- Any exceptions should be caught and presented to the user in a
  "useful" manner, if that is the (final) result of the operation.