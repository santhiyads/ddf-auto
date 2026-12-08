r"""Fill the DDF templates for the products of the input file - compulsory (coloured) columns first.
The work is done by src\template_filling\ (see its __init__.py for the flow).

Run from the project root (after the image search has run for these products):
  python src\fill_templates.py                      every product with a template
  python src\fill_templates.py --template Watches --limit 20
  python src\fill_templates.py --item <BARCODE>
  python src\fill_templates.py --llm local          models to ask: local, groq, local,groq (default
                                                    config.TEMPLATE_LLM), or "" for rules only
Writes output\templates\<Template>.xlsx and output\template_review.xlsx.
Reads the saved results (cache\cache.sqlite) and pages (cache\product_pages); searches nothing.
Products not searched yet are still filled from the input (known values + description), without pages."""
import argparse
import logging
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import config  # noqa: E402
from template_filling.fill_product import fill_all_templates  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(config.INPUT_FILE))
    parser.add_argument("--template", help="only this template, e.g. Watches")
    parser.add_argument("--item", help="only this BARCODE / ITEM")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--llm", default=config.TEMPLATE_LLM,
                        help='models for the columns rules leave empty: "local,groq", "local", "groq" or ""')
    parser.add_argument("--searched-only", action="store_true", help="only products the image search has finished")
    parser.add_argument("--online", choices=("groq", "gemini", "off"),
                        help="online answers with evidence for the cells still empty (asked when not given)")
    parser.add_argument("--ollama-url", help="Ollama server for this run, e.g. http://192.168.1.20:11434")
    parser.add_argument("--local-model", help="Ollama model for this run, e.g. qwen2.5:3b (default TEMPLATE_LLM_LOCAL_MODEL)")
    args = parser.parse_args()
    if args.local_model:
        config.TEMPLATE_LLM_LOCAL_MODEL = args.local_model
    if args.ollama_url:
        config.TEMPLATE_LLM_LOCAL_URL = args.ollama_url
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(message)s",
                        handlers=[logging.StreamHandler(sys.stdout)])
    from template_filling import online_answer
    online_answer.choose_provider(args.online, args.llm)
    fill_all_templates(args.input, template=args.template, item=args.item, limit=args.limit, llm=args.llm,
                       searched_only=args.searched_only)


if __name__ == "__main__":
    main()
