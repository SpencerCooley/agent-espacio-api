"""
Artifact type registry.

A code-based dictionary defining all supported artifact types.
This is version-controlled and serves both AI agents and documentation.

Each artifact type defines:
- key: Machine identifier (used in the database type field)
- name: Human-readable name
- description: Short summary
- ai_instructions: Detailed guidance for AI agents on how to use this artifact
- content_schema: JSON schema describing the content structure
- example_content: A complete example of valid content
- icon: Icon identifier for the UI
- category: Broad category for grouping

To add a new artifact type, simply add a new entry to ARTIFACT_TYPES.
"""

from typing import Any

ARTIFACT_TYPES: dict[str, dict[str, Any]] = {
    "note": {
        "key": "note",
        "name": "Note",
        "description": "A rich text note with inline formatting, images, tables, and embedded content.",
        "ai_instructions": (
            "Use this artifact to create structured text documents. "
            "The content follows the TipTap/ProseMirror document format: a JSON object with "
            "a 'type': 'doc' root containing an array of 'content' nodes.\n\n"
            "WHEN TO USE:\n"
            "  - Meeting notes, project documentation, planning docs\n"
            "  - Any content that needs rich formatting (bold, lists, tables, images)\n"
            "  - Content that references workspace assets (images, files)\n\n"
            "WHEN NOT TO USE:\n"
            "  - Raw code files (use markdown assets instead)\n"
            "  - Structured data that needs schemas (use JSON assets instead)\n"
            "  - Process workflows (use workflow artifacts instead)\n\n"
            "TOP-LEVEL STRUCTURE:\n"
            "{\n"
            '  "type": "doc",\n'
            '  "content": [...nodes...],\n'
            '  "linked_asset_ids": ["uuid-1", "uuid-2"]  // optional, auto-managed\n'
            "}\n\n"
            "NODE TYPES:\n"
            "  - paragraph: Text paragraph. Optional attrs: { textAlign: 'left'|'center'|'right'|'justify' }\n"
            "  - heading: Section heading. attrs: { level: 1|2|3, textAlign: ... }\n"
            "  - bulletList: Unordered list. Contains listItem children.\n"
            "  - orderedList: Ordered list. Contains listItem children.\n"
            "  - taskList: Checklist/task list. Contains taskItem children. Uses checkbox-style toggles.\n"
            "  - taskItem: A single checklist item. attrs: { checked: True|False }. Contains paragraph children. Nested lists supported.\n"
            "  - listItem: A single list item. Contains paragraph children.\n"
            "  - codeBlock: Preformatted code block. Optional attrs: { language: '...' }.\n"
            "  - blockquote: Blockquote style.\n"
            "  - horizontalRule: Thematic break (<hr>). No content, no attrs.\n"
            "  - image: Embedded image. attrs: { src: '/assets/{id}/download', "
            "'data-asset-id': '{uuid}', alt: '...', 'data-thumb-size': 512, textAlign: 'left'|'center'|'right' }\n"
            "  - table: Table. Contains tableRow children.\n"
            "  - tableRow: Table row. Contains tableCell or tableHeader children.\n"
            "  - tableCell: Standard table cell. Contains paragraph children.\n"
            "  - tableHeader: Header cell. Contains paragraph children.\n\n"
            "TEXT MARKS (inline formatting):\n"
            "  - bold: **bold text**\n"
            "  - italic: *italic text*\n"
            "  - underline: <u>underlined text</u>\n"
            "  - strike: ~~strikethrough text~~\n"
            "  - link: Hyperlink. attrs: { href: '...', target: '_blank' }\n"
            "  - code: Inline code.\n"
            "  - textStyle: Text color. attrs: { color: '#rrggbb' }. Use to set foreground color of text.\n"
            "  - highlight: Text highlight / background color. attrs: { color: '#rrggbb' }. Use to highlight text with a background color.\n\n"
            "IMAGE USAGE:\n"
            "  Images must first be uploaded as assets (POST /assets/upload). "
            "After upload, embed them in the note by adding an image node with "
            "'data-asset-id' set to the asset's UUID. The 'src' should use the "
            "download URL: /assets/{assetId}/download?thumb=512. "
            "Images support textAlignment via the 'textAlign' attribute.\n\n"
            "LINKED ASSET IDS:\n"
            "  The editor automatically populates 'linked_asset_ids' at the top level of "
            "the doc by scanning for all image nodes with 'data-asset-id'. "
            "This list must be kept in sync with the images in the document. "
            "When creating a note via API, include 'linked_asset_ids' in the content JSON "
            "or it will be auto-populated from image nodes. "
            "The backend updates each asset's file_meta.linked_artifact_ids bidirectionally.\n\n"
            "TABLES:\n"
            "  Tables are built as: table > tableRow > tableCell/tableHeader > paragraph > text. "
            "The first row is typically tableHeader for column headers. "
            "Tables support insert/delete rows and columns.\n\n"
            "COMMON PITFALLS:\n"
            "  1. Forgetting to upload images as assets BEFORE embedding them. "
            "     The image src must be a valid asset download URL.\n"
            "  2. Using 'text' nodes without wrapping them in a 'paragraph' node. "
            "     All text content must live inside a paragraph, heading, or table cell.\n"
            "  3. Missing the 'type': 'doc' root object. The content must be a full TipTap document.\n"
            "  4. Using 'taskList' without proper 'taskItem' children. Each taskItem must have a paragraph.\n\n"
            "WHEN CREATING A NOTE VIA API:\n"
            "  POST /artifacts with body:\n"
            '  { "name": "...", "type": "note", "folder_id": "...",\n'
            '    "content": { "type": "doc", "content": [...], "linked_asset_ids": [...] } }\n\n'
            "SOCIAL SHARING & DISCOVERABILITY:\n"
            "  The artifact `description` field is used for Open Graph cards, Twitter previews, search results, and feed cards.\n"
            "  Set a featured image by putting an image asset UUID in `meta.cover_asset_id`. The image appears in social\n"
            "  cards, the public feed, and search engine rich results. Both fields are optional but strongly\n"
            "  recommended for any note intended to be shared publicly or featured in the feed.\n"
            "  Update them via PUT /artifacts/{id} with { \"description\": \"...\", \"meta\": { \"cover_asset_id\": \"uuid\" } }.\n\n"
            "WHEN UPDATING:\n"
            "  PUT /artifacts/{id} with partial content. "
            "The editor uses auto-save (1.5s debounce) so batch changes before saving."
        ),
        "content_schema": {
            "type": "object",
            "required": ["content"],
            "properties": {
                "content": {
                    "type": "object",
                    "required": ["type"],
                    "properties": {
                        "type": {"const": "doc"},
                        "linked_asset_ids": {
                            "type": "array",
                            "items": {"type": "string", "format": "uuid"},
                            "description": "UUIDs of assets used in this note (auto-managed)"
                        },
                        "content": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["type"],
                                "properties": {
                                    "type": {
                                        "type": "string",
                                        "enum": [
                                            "paragraph", "heading", "bulletList", "orderedList",
                                            "taskList", "taskItem",
                                            "listItem", "codeBlock", "blockquote",
                                            "horizontalRule", "image",
                                            "table", "tableRow", "tableCell", "tableHeader"
                                        ]
                                    },
                                    "attrs": {
                                        "type": "object",
                                        "description": "Node attributes vary by type. "
                                        "heading: {level: 1|2|3, textAlign?}. "
                                        "paragraph: {textAlign?}. "
                                        "image: {src, 'data-asset-id', alt?, 'data-thumb-size'?, textAlign?}. "
                                        "codeBlock: {language?}."
                                    },
                                    "content": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "required": ["type"],
                                            "properties": {
                                                "type": {
                                                    "type": "string",
                                                    "enum": [
                                                        "text", "paragraph", "heading",
                                                        "bulletList", "orderedList",
                                                        "taskList", "taskItem", "listItem",
                                                        "tableRow", "tableCell", "tableHeader"
                                                    ]
                                                },
                                                "text": {"type": "string", "description": "Text content (text nodes only)"},
                                                "marks": {
                                                    "type": "array",
                                                    "items": {
                                                        "type": "object",
                                                        "required": ["type"],
                                                        "properties": {
                                                            "type": {
                                                                "type": "string",
                                                                "enum": ["bold", "italic", "underline", "strike", "link", "code", "textStyle", "highlight"]
                                                            },
                                                            "attrs": {
                                                                "type": "object",
                                                                "description": "Mark attributes, e.g. {href: '...'} for links"
                                                            }
                                                        }
                                                    }
                                                },
                                                "attrs": {
                                                    "type": "object",
                                                    "description": "Attributes for nested nodes"
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "example_content": {
            "content": {
                "type": "doc",
                "content": [
                    {
                        "type": "image",
                        "attrs": {
                            "alt": "Cover image - center aligned",
                            "src": "http://localhost:8000/assets/10e4bd58-3a89-4af5-9550-0a67b41be6a8/download?size=512",
                            "title": None,
                            "textAlign": "center",
                            "data-asset-id": "10e4bd58-3a89-4af5-9550-0a67b41be6a8",
                            "data-thumb-size": 512
                        }
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "center"
                        },
                        "content": [
                            {
                                "text": "Complete Note Formatting Reference",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "bold"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "center"
                        },
                        "content": [
                            {
                                "text": "This document demonstrates every formatting feature available in Agent Espacio notes. Each section shows a different capability with clear, descriptive text.",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 1,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "1. Inline Text Formatting",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "This is ",
                                "type": "text"
                            },
                            {
                                "text": "bold text",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "bold"
                                    }
                                ]
                            },
                            {
                                "text": " for emphasis. This is ",
                                "type": "text"
                            },
                            {
                                "text": "italic text",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "italic"
                                    }
                                ]
                            },
                            {
                                "text": " for citations. This is ",
                                "type": "text"
                            },
                            {
                                "text": "underlined text",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "underline"
                                    }
                                ]
                            },
                            {
                                "text": " for links (when not using the link tool). This is ",
                                "type": "text"
                            },
                            {
                                "text": "strikethrough text",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "strike"
                                    }
                                ]
                            },
                            {
                                "text": " for deletions. Inline code like ",
                                "type": "text"
                            },
                            {
                                "text": "npm install",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "code"
                                    }
                                ]
                            },
                            {
                                "text": " uses monospace formatting.",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Here is a hyperlink to ",
                                "type": "text"
                            },
                            {
                                "text": "Agent Espacio",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "link",
                                        "attrs": {
                                            "rel": "noopener noreferrer nofollow",
                                            "href": "https://espacio.ai",
                                            "class": None,
                                            "title": None,
                                            "target": "_blank"
                                        }
                                    }
                                ]
                            },
                            {
                                "text": " that opens in a new tab.",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 1,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "2. Text Color and Highlighting",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Text can be colored for emphasis: ",
                                "type": "text"
                            },
                            {
                                "text": "red warning text",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "textStyle",
                                        "attrs": {
                                            "color": "#e53935"
                                        }
                                    }
                                ]
                            },
                            {
                                "text": ", ",
                                "type": "text"
                            },
                            {
                                "text": "blue informational text",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "textStyle",
                                        "attrs": {
                                            "color": "#1e88e5"
                                        }
                                    }
                                ]
                            },
                            {
                                "text": ", or ",
                                "type": "text"
                            },
                            {
                                "text": "green success text",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "textStyle",
                                        "attrs": {
                                            "color": "#43a047"
                                        }
                                    }
                                ]
                            },
                            {
                                "text": ".",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Background highlighting works too: ",
                                "type": "text"
                            },
                            {
                                "text": "yellow highlight",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "highlight",
                                        "attrs": {
                                            "color": "#ffeb3b"
                                        }
                                    }
                                ]
                            },
                            {
                                "text": ", ",
                                "type": "text"
                            },
                            {
                                "text": "green highlight",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "highlight",
                                        "attrs": {
                                            "color": "#a5d6a7"
                                        }
                                    }
                                ]
                            },
                            {
                                "text": ", ",
                                "type": "text"
                            },
                            {
                                "text": "blue highlight",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "highlight",
                                        "attrs": {
                                            "color": "#90caf9"
                                        }
                                    }
                                ]
                            },
                            {
                                "text": ".",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Combined: ",
                                "type": "text"
                            },
                            {
                                "text": "red text with yellow background",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "textStyle",
                                        "attrs": {
                                            "color": "#e53935"
                                        }
                                    },
                                    {
                                        "type": "highlight",
                                        "attrs": {
                                            "color": "#ffeb3b"
                                        }
                                    }
                                ]
                            },
                            {
                                "text": " for maximum visibility.",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 1,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "3. Paragraph Alignments",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "This paragraph is left-aligned (the default). Most body text uses left alignment for natural reading flow in Western languages.",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "center"
                        },
                        "content": [
                            {
                                "text": "This paragraph is center-aligned. Useful for titles, captions, or call-to-action text.",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "right"
                        },
                        "content": [
                            {
                                "text": "This paragraph is right-aligned. Sometimes used for signatures, dates, or Arabic/Hebrew text.",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "justify"
                        },
                        "content": [
                            {
                                "text": "This paragraph is fully justified. The text is spread evenly across the line width, creating clean edges on both left and right sides. This is commonly used in formal documents, newspapers, and academic papers where a neat block appearance is desired.",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 1,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "4. Headings and Hierarchy",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 1,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Heading 1 - Main Title",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "highlight",
                                        "attrs": {
                                            "color": "#ef9a9a"
                                        }
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 2,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Heading 2 - Section",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "highlight",
                                        "attrs": {
                                            "color": "#ef9a9a"
                                        }
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 3,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Heading 3 - Subsection",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "highlight",
                                        "attrs": {
                                            "color": "#ef9a9a"
                                        }
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 3,
                            "textAlign": "right"
                        },
                        "content": [
                            {
                                "text": "Heading 3 - Right Aligned",
                                "type": "text",
                                "marks": [
                                    {
                                        "type": "textStyle",
                                        "attrs": {
                                            "color": "#1e88e5"
                                        }
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "horizontalRule"
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 1,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "5. Lists",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Unordered lists use bullet points:",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "bulletList",
                        "content": [
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "First item",
                                                "type": "text"
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "Second item with ",
                                                "type": "text"
                                            },
                                            {
                                                "text": "colored text",
                                                "type": "text",
                                                "marks": [
                                                    {
                                                        "type": "textStyle",
                                                        "attrs": {
                                                            "color": "#e53935"
                                                        }
                                                    }
                                                ]
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "Third item with ",
                                                "type": "text"
                                            },
                                            {
                                                "text": "color and highlight",
                                                "type": "text",
                                                "marks": [
                                                    {
                                                        "type": "textStyle",
                                                        "attrs": {
                                                            "color": "rgb(229, 57, 53)"
                                                        }
                                                    },
                                                    {
                                                        "type": "highlight",
                                                        "attrs": {
                                                            "color": "#90caf9"
                                                        }
                                                    }
                                                ]
                                            }
                                        ]
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Ordered lists use numbers:",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "orderedList",
                        "attrs": {
                            "type": None,
                            "start": 1
                        },
                        "content": [
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "Step one",
                                                "type": "text"
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "Step two",
                                                "type": "text"
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "Step three",
                                                "type": "text"
                                            }
                                        ]
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Task lists with checkboxes:",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "taskList",
                        "content": [
                            {
                                "type": "taskItem",
                                "attrs": {
                                    "checked": True
                                },
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "Completed task",
                                                "type": "text"
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "taskItem",
                                "attrs": {
                                    "checked": True
                                },
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "Another completed task",
                                                "type": "text"
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "taskItem",
                                "attrs": {
                                    "checked": False
                                },
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "Pending task",
                                                "type": "text"
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "taskItem",
                                "attrs": {
                                    "checked": False
                                },
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "Another pending task",
                                                "type": "text"
                                            }
                                        ]
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 1,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "6. Nested Lists",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Lists can be nested to create hierarchies:",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "bulletList",
                        "content": [
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "Level 1 bullet",
                                                "type": "text"
                                            }
                                        ]
                                    },
                                    {
                                        "type": "bulletList",
                                        "content": [
                                            {
                                                "type": "listItem",
                                                "content": [
                                                    {
                                                        "type": "paragraph",
                                                        "attrs": {
                                                            "textAlign": "left"
                                                        },
                                                        "content": [
                                                            {
                                                                "text": "Level 2 bullet",
                                                                "type": "text"
                                                            }
                                                        ]
                                                    },
                                                    {
                                                        "type": "bulletList",
                                                        "content": [
                                                            {
                                                                "type": "listItem",
                                                                "content": [
                                                                    {
                                                                        "type": "paragraph",
                                                                        "attrs": {
                                                                            "textAlign": "left"
                                                                        },
                                                                        "content": [
                                                                            {
                                                                                "text": "Level 3 bullet",
                                                                                "type": "text"
                                                                            }
                                                                        ]
                                                                    },
                                                                    {
                                                                        "type": "bulletList",
                                                                        "content": [
                                                                            {
                                                                                "type": "listItem",
                                                                                "content": [
                                                                                    {
                                                                                        "type": "paragraph",
                                                                                        "attrs": {
                                                                                            "textAlign": "left"
                                                                                        },
                                                                                        "content": [
                                                                                            {
                                                                                                "text": "Level 4 bullet",
                                                                                                "type": "text"
                                                                                            }
                                                                                        ]
                                                                                    }
                                                                                ]
                                                                            }
                                                                        ]
                                                                    }
                                                                ]
                                                            }
                                                        ]
                                                    }
                                                ]
                                            }
                                        ]
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Ordered lists can nest too:",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "orderedList",
                        "attrs": {
                            "type": None,
                            "start": 1
                        },
                        "content": [
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "attrs": {
                                            "textAlign": "left"
                                        },
                                        "content": [
                                            {
                                                "text": "First ordered item",
                                                "type": "text"
                                            }
                                        ]
                                    },
                                    {
                                        "type": "orderedList",
                                        "attrs": {
                                            "type": None,
                                            "start": 1
                                        },
                                        "content": [
                                            {
                                                "type": "listItem",
                                                "content": [
                                                    {
                                                        "type": "paragraph",
                                                        "attrs": {
                                                            "textAlign": "left"
                                                        },
                                                        "content": [
                                                            {
                                                                "text": "Nested ordered item",
                                                                "type": "text"
                                                            }
                                                        ]
                                                    },
                                                    {
                                                        "type": "orderedList",
                                                        "attrs": {
                                                            "type": None,
                                                            "start": 1
                                                        },
                                                        "content": [
                                                            {
                                                                "type": "listItem",
                                                                "content": [
                                                                    {
                                                                        "type": "paragraph",
                                                                        "attrs": {
                                                                            "textAlign": "left"
                                                                        },
                                                                        "content": [
                                                                            {
                                                                                "text": "Deeply nested",
                                                                                "type": "text"
                                                                            }
                                                                        ]
                                                                    }
                                                                ]
                                                            }
                                                        ]
                                                    }
                                                ]
                                            }
                                        ]
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "horizontalRule"
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 1,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "7. Blockquote",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "blockquote",
                        "content": [
                            {
                                "type": "paragraph",
                                "attrs": {
                                    "textAlign": "left"
                                },
                                "content": [
                                    {
                                        "text": "A blockquote is used for quotations, important callouts, or distinguished sections of text. It renders with a left border and subtle background styling.",
                                        "type": "text"
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 1,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "8. Tables",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Tables support headers, colored text, and alignment:",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "table",
                        "content": [
                            {
                                "type": "tableRow",
                                "content": [
                                    {
                                        "type": "tableHeader",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "Feature",
                                                        "type": "text",
                                                        "marks": [
                                                            {
                                                                "type": "bold"
                                                            }
                                                        ]
                                                    }
                                                ]
                                            }
                                        ]
                                    },
                                    {
                                        "type": "tableHeader",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "Status",
                                                        "type": "text",
                                                        "marks": [
                                                            {
                                                                "type": "bold"
                                                            }
                                                        ]
                                                    }
                                                ]
                                            }
                                        ]
                                    },
                                    {
                                        "type": "tableHeader",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "Notes",
                                                        "type": "text",
                                                        "marks": [
                                                            {
                                                                "type": "bold"
                                                            }
                                                        ]
                                                    }
                                                ]
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "tableRow",
                                "content": [
                                    {
                                        "type": "tableCell",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "Bold text",
                                                        "type": "text"
                                                    }
                                                ]
                                            }
                                        ]
                                    },
                                    {
                                        "type": "tableCell",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "Supported",
                                                        "type": "text",
                                                        "marks": [
                                                            {
                                                                "type": "bold"
                                                            }
                                                        ]
                                                    }
                                                ]
                                            }
                                        ]
                                    },
                                    {
                                        "type": "tableCell",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "Standard emphasis",
                                                        "type": "text"
                                                    }
                                                ]
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "tableRow",
                                "content": [
                                    {
                                        "type": "tableCell",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "Colored text",
                                                        "type": "text",
                                                        "marks": [
                                                            {
                                                                "type": "textStyle",
                                                                "attrs": {
                                                                    "color": "#e53935"
                                                                }
                                                            },
                                                            {
                                                                "type": "highlight",
                                                                "attrs": {
                                                                    "color": "#a5d6a7"
                                                                }
                                                            }
                                                        ]
                                                    }
                                                ]
                                            }
                                        ]
                                    },
                                    {
                                        "type": "tableCell",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "Supported",
                                                        "type": "text"
                                                    }
                                                ]
                                            }
                                        ]
                                    },
                                    {
                                        "type": "tableCell",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "Color + highlight combo",
                                                        "type": "text"
                                                    }
                                                ]
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "tableRow",
                                "content": [
                                    {
                                        "type": "tableCell",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "Italic text",
                                                        "type": "text",
                                                        "marks": [
                                                            {
                                                                "type": "italic"
                                                            }
                                                        ]
                                                    }
                                                ]
                                            }
                                        ]
                                    },
                                    {
                                        "type": "tableCell",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "Supported",
                                                        "type": "text",
                                                        "marks": [
                                                            {
                                                                "type": "italic"
                                                            }
                                                        ]
                                                    }
                                                ]
                                            }
                                        ]
                                    },
                                    {
                                        "type": "tableCell",
                                        "attrs": {
                                            "align": None,
                                            "colspan": 1,
                                            "rowspan": 1,
                                            "colwidth": None
                                        },
                                        "content": [
                                            {
                                                "type": "paragraph",
                                                "attrs": {
                                                    "textAlign": None
                                                },
                                                "content": [
                                                    {
                                                        "text": "For citations and emphasis",
                                                        "type": "text"
                                                    }
                                                ]
                                            }
                                        ]
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 1,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "9. Code Blocks",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Multi-line code blocks with optional language highlighting:",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "codeBlock",
                        "attrs": {
                            "language": "python"
                        },
                        "content": [
                            {
                                "text": "def hello_world():\n    \"\"\"A simple greeting function.\"\"\"\n    message = \"Hello, Agent Espacio!\"\n    print(message)\n    return message\n\n# Call the function\nresult = hello_world()",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "heading",
                        "attrs": {
                            "level": 1,
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "10. Embedded Images",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Images can be aligned left, center, or right:",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "image",
                        "attrs": {
                            "alt": "Center aligned image",
                            "src": "http://localhost:8000/assets/1d23199a-eea3-4398-ad81-e795b3098bf1/download?size=512",
                            "title": None,
                            "textAlign": "center",
                            "data-asset-id": "1d23199a-eea3-4398-ad81-e795b3098bf1",
                            "data-thumb-size": 512
                        }
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "center"
                        },
                        "content": [
                            {
                                "text": "Center-aligned image with caption below.",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "image",
                        "attrs": {
                            "alt": "Default aligned image",
                            "src": "http://localhost:8000/assets/bc8ab8be-9878-4075-96af-1e4056da4f20/download?size=512",
                            "title": None,
                            "textAlign": None,
                            "data-asset-id": "bc8ab8be-9878-4075-96af-1e4056da4f20",
                            "data-thumb-size": 512
                        }
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "left"
                        },
                        "content": [
                            {
                                "text": "Default left-aligned image (no textAlign attribute).",
                                "type": "text"
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": None
                        }
                    },
                    {
                        "type": "image",
                        "attrs": {
                            "alt": "Right aligned image",
                            "src": "http://localhost:8000/assets/95ffd488-3e4c-4a17-a4e3-c1d885c6e0d6/download?size=512",
                            "title": None,
                            "textAlign": "right",
                            "data-asset-id": "95ffd488-3e4c-4a17-a4e3-c1d885c6e0d6",
                            "data-thumb-size": 512
                        }
                    },
                    {
                        "type": "paragraph",
                        "attrs": {
                            "textAlign": "right"
                        },
                        "content": [
                            {
                                "text": "Right-aligned image with right-aligned caption.",
                                "type": "text"
                            }
                        ]
                    }
                ],
                "linked_asset_ids": [
                    "10e4bd58-3a89-4af5-9550-0a67b41be6a8",
                    "1d23199a-eea3-4398-ad81-e795b3098bf1",
                    "bc8ab8be-9878-4075-96af-1e4056da4f20",
                    "95ffd488-3e4c-4a17-a4e3-c1d885c6e0d6"
                ]
            }
        },
        "icon": "note",
        "category": "productivity"
    },
    "workflow": {
        "key": "workflow",
        "name": "Workflow",
        "icon": "workflow",
        "description": "Visual, collaborative process builder for repeatable agentic workflows. Nodes + edges represent actions, AI steps, human approvals, and decisions.",
        "ai_instructions": (
            "Use this artifact to design and execute repeatable agentic processes. "
            "A workflow is a directed graph of nodes (steps) connected by edges (transitions).\n\n"
            "WHEN TO USE:\n"
            "  - Multi-step processes that an AI agent will execute\n"
            "  - Processes that require human approval at certain points\n"
            "  - Documenting standard operating procedures for AI execution\n"
            "  - Creating reusable recipes that can be shared across projects\n\n"
            "WHEN NOT TO USE:\n"
            "  - Simple one-off tasks (just write the instructions directly)\n"
            "  - Complex branching logic with many conditions (use code/scripts)\n"
            "  - Real-time collaborative editing (use note artifacts instead)\n\n"
            "TOP-LEVEL STRUCTURE:\n"
            "{\n"
            '  "nodes": [...],\n'
            '  "edges": [...],\n'
            '  "viewport": { "x": 0, "y": 0, "zoom": 1 },  // optional, canvas pan/zoom state\n'
            '  "linked_workflow_ids": ["uuid-1"],  // optional, referenced sub-workflows\n'
            '  "linked_item_ids": ["uuid-2"]      // optional, linked folders/assets/artifacts\n'
            "}\n\n"
            "NODE STRUCTURE:\n"
            "Each node has:\n"
            "  - id: unique string (e.g., 'node-1')\n"
            "  - type: one of the node types below\n"
            "  - position: { x: number, y: number } for canvas layout\n"
            "  - data: { title, description?, prompt?, code?, parameters?, linked_item_id?, linked_item_type? }\n\n"
            "NODE TYPES:\n"
            "  - action: Regular process step. Title + description + optional code.\n"
            "  - ai_action: AI-generated step. Has a 'prompt' field for the AI prompt template.\n"
            "               Parameters may include model, temperature, output format, etc.\n"
            "  - human_in_loop: Pause for human review/approval. Parameters may include approval_required.\n"
            "  - espacio_action: Native Agent Espacio action. Parameters must include 'action' key:\n"
            "                    create_folder, create_artifact, upload_asset, update_artifact, share_folder, share_asset\n"
            "  - decision: Branching logic. Parameters must include 'conditions' array:\n"
            "              [{ label: 'Yes', target: 'node-id' }, { label: 'No', target: 'node-id' }]\n"
            "  - code: Small executable script. Has a 'code' field with the script text.\n"
            "  - data_reference: Link to existing workspace item. Has linked_item_id + linked_item_type.\n"
            "  - workflow_reference: Reference to another workflow. Has linked_item_id (the workflow ID).\n"
            "  - readme: Documentation node with no connection handles. Provides context for the workflow.\n"
            "           Has a 'description' field (supports multi-line text). No code, no parameters.\n"
            "           Used for prerequisites, explanations, and notes. Not executable.\n\n"
            "EDGE STRUCTURE:\n"
            "Each edge has:\n"
            "  - id: unique string (e.g., 'edge-1')\n"
            "  - source: source node id\n"
            "  - target: target node id\n"
            "  - label?: optional text label (e.g., 'Yes', 'No', 'Next')\n"
            "  - sourceHandle?: optional handle identifier for decision branches\n\n"
            "AI EXECUTION GUIDE:\n"
            "1. Read all 'readme' nodes first to understand prerequisites and context.\n"
            "2. Find the start node(s) — nodes with no incoming edges.\n"
            "3. Execute each node sequentially following edge directions.\n"
            "4. For 'ai_action' nodes: read the prompt template, substitute parameters, execute.\n"
            "5. For 'human_in_loop' nodes: pause execution and wait for human signal.\n"
            "6. For 'decision' nodes: evaluate conditions and follow the matching branch edge.\n"
            "7. For 'espacio_action' nodes: call the Agent Espacio API directly.\n"
            "8. For 'code' nodes: execute the script in a safe environment.\n"
            "9. For 'workflow_reference' nodes: recursively execute the referenced workflow.\n"
            "10. Skip 'readme' nodes during execution — they are documentation only.\n"
            "11. Continue until reaching a node with no outgoing edges (terminal).\n\n"
            "COMMON PITFALLS:\n"
            "  1. Uploading files to the wrong folder. Always check the folder roles in the workflow:\n"
            "     - stills/ = original images, animated/ = generated videos, parent/ = final output\n"
            "  2. Not reading readme nodes before execution. They contain prerequisites.\n"
            "  3. Forgetting to handle 'human_in_loop' nodes — you must wait for human confirmation.\n"
            "  4. Using decision nodes without matching edge labels. Each outgoing edge must have\n"
            "     a 'label' that matches one of the condition labels in the decision node.\n"
            "  5. Creating duplicate asset IDs when uploading files. Always check if the file exists first.\n"
            "  6. Not cleaning up temp files after execution. Always delete /tmp/ workspace after completion.\n"
            "  7. Using 'workflow_reference' without verifying the referenced workflow exists.\n"
            "  8. Nodes overlapping in the UI. Always provide spacious positions with ~200px vertical\n"
            "     spacing and horizontal offsets for branch nodes.\n"
            "  9. Referencing local workspace conventions (like '/ai-sessions/') in node descriptions.\n"
            "     Workflow descriptions should be platform-agnostic.\n\n"
            "NODE TYPE DETAILS:\n"
            "  - espacio_action: The 'action' parameter must be one of:\n"
            "      create_folder, create_artifact, upload_asset, update_artifact, share_folder, share_asset\n"
            "    Each action requires specific additional parameters.\n"
            "  - decision: The 'conditions' array defines branches. Each condition has:\n"
            "      { label: 'Yes', target: 'node-id', criteria: 'width > height' }\n"
            "    The edge from a decision node MUST have a 'label' matching the condition label.\n"
            "    The 'sourceHandle' field is used by the UI editor but is not required for API-created workflows.\n"
            "  - readme: No connection handles, no edges. Place at the top of the workflow for context.\n"
            "    Use for: prerequisites, expected inputs, expected outputs, troubleshooting notes.\n"
            "  - ai_action: Use for AI generation tasks (images, text, video, audio).\n"
            "    Use 'espacio_action' for workspace API operations, not 'ai_action'.\n\n"
            "NODE POSITIONING:\n"
            "  - Use ~200px vertical spacing between nodes (e.g., y: 200, y: 400, y: 600).\n"
            "  - Offset branch nodes horizontally (e.g., +250px for right branches, -250px for left).\n"
            "  - Place 'readme' nodes above the main flow (y: -100).\n"
            "  - Decision nodes should have their branch targets offset to avoid overlap.\n\n"
            "WHEN CREATING A WORKFLOW VIA API:\n"
            "  POST /artifacts with body:\n"
            '  { "name": "...", "type": "workflow", "folder_id": "...",\n'
            '    "content": { "nodes": [...], "edges": [...] } }\n\n'
            "WHEN UPDATING:\n"
            "  PUT /artifacts/{id} with the full updated content.\n"
            "  The editor auto-saves (1.5s debounce) so batch changes before saving.\n\n"
            "SHARING WORKFLOWS:\n"
            "  Workflows can be made public via is_public=True. This generates a public_magic_id\n"
            "  that allows anyone to view the workflow without authentication.\n"
            "  Public workflows are read-only.\n\n"
            "SOCIAL SHARING & DISCOVERABILITY:\n"
            "  The artifact `description` field is used for Open Graph cards, Twitter previews, search results, and feed cards.\n"
            "  Set a featured image by putting an image asset UUID in `meta.cover_asset_id`. The image appears in social\n"
            "  cards, the public feed, and search engine rich results. Both fields are optional but strongly\n"
            "  recommended for any workflow intended to be shared publicly or featured in the feed.\n"
            "  Update them via PUT /artifacts/{id} with { \"description\": \"...\", \"meta\": { \"cover_asset_id\": \"uuid\" } }."
        ),
        "content_schema": {
            "type": "object",
            "required": ["nodes", "edges"],
            "properties": {
                "nodes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["id", "type", "position", "data"],
                        "properties": {
                            "id": {"type": "string", "description": "Unique node identifier"},
                            "type": {
                                "type": "string",
                                "enum": ["action", "ai_action", "human_in_loop", "espacio_action", "decision", "code", "data_reference", "workflow_reference", "readme"],
                                "description": "Node type"
                            },
                            "position": {
                                "type": "object",
                                "required": ["x", "y"],
                                "properties": {
                                    "x": {"type": "number"},
                                    "y": {"type": "number"}
                                }
                            },
                            "data": {
                                "type": "object",
                                "required": ["title"],
                                "properties": {
                                    "title": {"type": "string", "description": "Node display title"},
                                    "description": {"type": "string", "description": "Optional detailed description"},
                                    "prompt": {"type": "string", "description": "AI prompt template (for ai_action nodes)"},
                                    "code": {"type": "string", "description": "Script code (for code nodes)"},
                                    "linked_item_id": {"type": "string", "format": "uuid", "description": "Linked workspace item ID"},
                                    "linked_item_type": {"type": "string", "enum": ["folder", "asset", "artifact"], "description": "Type of linked item"},
                                    "parameters": {
                                        "type": "object",
                                        "description": "Type-specific configuration parameters"
                                    }
                                }
                            }
                        }
                    }
                },
                "edges": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["id", "source", "target"],
                        "properties": {
                            "id": {"type": "string", "description": "Unique edge identifier"},
                            "source": {"type": "string", "description": "Source node ID"},
                            "target": {"type": "string", "description": "Target node ID"},
                            "label": {"type": "string", "description": "Optional edge label text"},
                            "sourceHandle": {"type": "string", "description": "Optional source handle for decision branches"}
                        }
                    }
                },
                "viewport": {
                    "type": "object",
                    "required": ["x", "y", "zoom"],
                    "properties": {
                        "x": {"type": "number", "description": "Canvas pan X offset"},
                        "y": {"type": "number", "description": "Canvas pan Y offset"},
                        "zoom": {"type": "number", "description": "Canvas zoom level (1 = 100%)"}
                    },
                    "description": "Saved canvas pan/zoom state for consistent viewing"
                },
                "linked_workflow_ids": {
                    "type": "array",
                    "items": {"type": "string", "format": "uuid"},
                    "description": "UUIDs of referenced sub-workflows"
                },
                "linked_item_ids": {
                    "type": "array",
                    "items": {"type": "string", "format": "uuid"},
                    "description": "UUIDs of linked workspace items"
                },
                "is_public": {
                    "type": "boolean",
                    "default": False,
                    "description": "Whether this workflow is publicly viewable"
                },
                "public_magic_id": {
                    "type": "string",
                    "format": "uuid",
                    "description": "Auto-generated public access token (set when is_public=True)"
                }
            }
        },
        "example_content": {
            "content": {
                "edges": [
                    {
                        "id": "e1",
                        "label": "ready",
                        "source": "setup",
                        "target": "generate"
                    },
                    {
                        "id": "e2",
                        "label": "generated",
                        "source": "generate",
                        "target": "review"
                    },
                    {
                        "id": "e3",
                        "label": "reviewed",
                        "source": "review",
                        "target": "approved"
                    },
                    {
                        "id": "e4",
                        "label": "Yes",
                        "source": "approved",
                        "target": "gallery"
                    },
                    {
                        "id": "e5",
                        "label": "No",
                        "source": "approved",
                        "target": "post-mortem"
                    },
                    {
                        "id": "e6",
                        "label": "retry",
                        "source": "post-mortem",
                        "target": "generate"
                    },
                    {
                        "id": "e7",
                        "label": "created",
                        "source": "gallery",
                        "target": "generate-videos"
                    },
                    {
                        "id": "e8",
                        "label": "animated",
                        "source": "generate-videos",
                        "target": "concat-video"
                    },
                    {
                        "id": "e9",
                        "label": "concatenated",
                        "source": "concat-video",
                        "target": "upload-video"
                    },
                    {
                        "id": "e10",
                        "label": "uploaded",
                        "source": "upload-video",
                        "target": "want-composer"
                    },
                    {
                        "id": "e11",
                        "label": "Yes",
                        "source": "want-composer",
                        "target": "composer"
                    },
                    {
                        "id": "e12",
                        "label": "No",
                        "source": "want-composer",
                        "target": "done"
                    },
                    {
                        "id": "e13",
                        "label": "complete",
                        "source": "composer",
                        "target": "done"
                    }
                ],
                "nodes": [
                    {
                        "id": "readme",
                        "data": {
                            "title": "Travel Story Workflow",
                            "description": "Creates a travel story with AI-generated images, video gallery, and an optional composer.\n\nPrerequisites:\n- Destination name\n- Photo style preference\n\nSteps:\n1. Interview human about travel details\n2. Generate images with AI\n3. Human reviews\n4. If rejected: discuss and retry\n5. Create gallery in Espacio\n6. Generate videos from images\n7. Concatenate with ffmpeg\n8. Upload video\n9. Optionally create composer story"
                        },
                        "type": "readme",
                        "position": {
                            "x": 100,
                            "y": -100
                        }
                    },
                    {
                        "id": "setup",
                        "data": {
                            "title": "Interview Human",
                            "description": "Ask the human about their travel journey and collect details in preparation for image generation"
                        },
                        "type": "action",
                        "position": {
                            "x": 100,
                            "y": 50
                        }
                    },
                    {
                        "id": "generate",
                        "data": {
                            "title": "Generate Travel Images",
                            "prompt": "Generate 5 high-quality travel photographs of the destination with consistent lighting and composition style.",
                            "parameters": {
                                "count": 5,
                                "model": "flux-schnell"
                            },
                            "description": "Use AI to generate 5 travel photos"
                        },
                        "type": "ai_action",
                        "position": {
                            "x": 100,
                            "y": 200
                        }
                    },
                    {
                        "id": "review",
                        "data": {
                            "title": "Review Images",
                            "parameters": {
                                "approval_required": True
                            },
                            "description": "Human reviews the generated travel photos"
                        },
                        "type": "human_in_loop",
                        "position": {
                            "x": 100,
                            "y": 350
                        }
                    },
                    {
                        "id": "approved",
                        "data": {
                            "title": "Images Approved?",
                            "parameters": {
                                "conditions": [
                                    {
                                        "label": "Yes",
                                        "target": "gallery",
                                        "criteria": "Approved"
                                    },
                                    {
                                        "label": "No",
                                        "target": "post-mortem",
                                        "criteria": "Discuss and retry"
                                    }
                                ]
                            },
                            "description": "Branch based on human review"
                        },
                        "type": "decision",
                        "position": {
                            "x": 100,
                            "y": 500
                        }
                    },
                    {
                        "id": "post-mortem",
                        "data": {
                            "title": "Discuss and Refine",
                            "prompt": "The human rejected the generated images. Ask what specifically was wrong (style, subject, quality, etc.) and propose a revised prompt or concept. Update the session notes with the feedback.",
                            "parameters": {},
                            "description": "Discuss with human why images were rejected and refine prompt/concept"
                        },
                        "type": "ai_action",
                        "position": {
                            "x": -200,
                            "y": 500
                        }
                    },
                    {
                        "id": "gallery",
                        "data": {
                            "title": "Create Gallery",
                            "parameters": {
                                "name": "Travel Photos",
                                "type": "gallery",
                                "action": "create_artifact"
                            },
                            "description": "Create a gallery artifact in Agent Espacio"
                        },
                        "type": "espacio_action",
                        "position": {
                            "x": 350,
                            "y": 500
                        }
                    },
                    {
                        "id": "generate-videos",
                        "data": {
                            "title": "Generate Videos from Images",
                            "prompt": "For each generated travel image, use an image-to-video model (e.g., wan-video/wan-2.2-i2v-fast) to create a 3-second animated clip. Save as MP4.",
                            "parameters": {
                                "model": "wan-video/wan-2.2-i2v-fast",
                                "duration": 3
                            },
                            "description": "Use Replicate API to animate each image into a short video"
                        },
                        "type": "ai_action",
                        "position": {
                            "x": 350,
                            "y": 700
                        }
                    },
                    {
                        "id": "concat-video",
                        "data": {
                            "code": "import subprocess\nimport glob\n\nfiles = sorted(glob.glob('*.mp4'))\nwith open('concat_list.txt', 'w') as f:\n    for file in files:\n        f.write(f\"file '{file}'\n\")\n\nsubprocess.run([\n    'ffmpeg', '-f', 'concat', '-safe', '0', '-i', 'concat_list.txt',\n    '-c', 'copy', 'travel_montage.mp4'\n])",
                            "title": "Concatenate Videos",
                            "description": "Use ffmpeg to concatenate all video clips into one travel montage"
                        },
                        "type": "code",
                        "position": {
                            "x": 350,
                            "y": 900
                        }
                    },
                    {
                        "id": "upload-video",
                        "data": {
                            "title": "Upload Video",
                            "parameters": {
                                "file": "travel_montage.mp4",
                                "action": "upload_asset"
                            },
                            "description": "Upload the concatenated travel montage to Espacio"
                        },
                        "type": "espacio_action",
                        "position": {
                            "x": 350,
                            "y": 1100
                        }
                    },
                    {
                        "id": "want-composer",
                        "data": {
                            "title": "Create Composer Story?",
                            "parameters": {
                                "conditions": [
                                    {
                                        "label": "Yes",
                                        "target": "composer",
                                        "criteria": "Build story"
                                    },
                                    {
                                        "label": "No",
                                        "target": "done",
                                        "criteria": "Finish"
                                    }
                                ]
                            },
                            "description": "Does the human want a composed story?"
                        },
                        "type": "decision",
                        "position": {
                            "x": 350,
                            "y": 1300
                        }
                    },
                    {
                        "id": "composer",
                        "data": {
                            "title": "Create Composer",
                            "parameters": {
                                "name": "My Travel Story",
                                "type": "composer",
                                "action": "create_artifact"
                            },
                            "description": "Create a composer story with gallery + video"
                        },
                        "type": "espacio_action",
                        "position": {
                            "x": 600,
                            "y": 1300
                        }
                    },
                    {
                        "id": "done",
                        "data": {
                            "title": "Done",
                            "description": "Notify the user of the finished task and write a short review of accomplishments"
                        },
                        "type": "action",
                        "position": {
                            "x": 600,
                            "y": 1500
                        }
                    }
                ],
                "viewport": {
                    "x": 0,
                    "y": 0,
                    "zoom": 1
                }
            }
        },
        "icon": "account_tree",
        "category": "orchestration"
    },
    "map": {
        "key": "map",
        "name": "Map",
        "description": "An interactive geospatial map with positionable viewport, zoom, and deck.gl data visualization support.",
        "ai_instructions": (
            "Use this artifact to create and save interactive maps. "
            "The map stores viewport state (center lat/lng, zoom, pitch, bearing, and bounds) so that "
            "when a human opens it later, the map is exactly where they left it.\n\n"
            "WHEN TO USE:\n"
            "  - Geospatial data visualization (points, polygons, heatmaps)\n"
            "  - Location-based project planning or documentation\n"
            "  - Creating map-based reports or dashboards\n\n"
            "WHEN NOT TO USE:\n"
            "  - Static images of maps (use image assets instead)\n"
            "  - Tabular location data without spatial visualization (use note or JSON asset)\n\n"
            "TOP-LEVEL STRUCTURE:\n"
            "{\n"
            '  "viewport": {\n'
            '    "latitude": 20.0,      // Center latitude (-90 to 90)\n'
            '    "longitude": 0.0,     // Center longitude (-180 to 180)\n'
            '    "zoom": 2.0,          // Zoom level (0 = world, 20 = building)\n'
            '    "pitch": 0.0,         // Tilt angle in degrees (0 = top-down)\n'
            '    "bearing": 0.0,       // Rotation in degrees (0 = north up)\n'
            '    "bounds": {\n'
            '      "north": 85.0,      // Bounding box north latitude\n'
            '      "south": -85.0,     // Bounding box south latitude\n'
            '      "east": 180.0,      // Bounding box east longitude\n'
            '      "west": -180.0      // Bounding box west longitude\n'
            '    }\n'
            '  },\n'
            '  "style": "carto-voyager",      // Map tile style (carto-voyager, osm, dark-matter, google-satellite)\n'
            '  "layers": [],                  // Array of deck.gl layers (optional, future feature)\n'
            '  "geojson": {                   // GeoJSON FeatureCollection for user-drawn geometries\n'
            '    "type": "FeatureCollection",\n'
            '    "features": [                  // Array of Point, LineString, MultiLineString, Polygon, MultiPolygon features\n'
            '      {\n'
            '        "type": "Feature",\n'
            '        "id": "feat-123",\n'
            '        "geometry": { "type": "Point", "coordinates": [lng, lat] },\n'
            '        "properties": {\n'
            '          "name": "Waypoint 1",\n'
            '          "description": "Landing zone",\n'
            '          "style": { "color": "#1976d2", "markerSize": 28, "markerOpacity": 1, "fillOpacity": 0.3, "lineOpacity": 1, "strokeWidth": 2 },\n'
            '          "associations": [\n'
            '            { "type": "artifact", "id": "uuid", "name": "Flight Plan", "kind": "note" }\n'
            '          ],\n'
            '          "metadata": { "altitude": "100m", "restricted": True }\n'
            '        }\n'
            '      }\n'
            '    ]\n'
            '  }\n'
            "}\n\n"
            "VIEWPORT FIELDS:\n"
            "  - latitude: Center latitude of the map view\n"
            "  - longitude: Center longitude of the map view\n"
            "  - zoom: Zoom level (0 = world, 10 = city, 15 = street, 20 = building)\n"
            "  - pitch: Camera tilt in degrees (0 = straight down, 60 = oblique)\n"
            "  - bearing: Camera rotation in degrees (0 = north at top)\n"
            "  - bounds: Geographic bounding box (north, south, east, west) as float values\n\n"
            "FEATURE PROPERTIES:\n"
            "  - name: Display name for the geometry (e.g., 'Waypoint 1', 'Prohibited Area')\n"
            "  - description: Optional description text\n"
            "  - style.color: Hex color string for the feature\n"
            "  - style.fillOpacity: Fill opacity (0-1) for polygons\n"
            "  - style.lineOpacity: Line opacity (0-1) for lines\n"
            "  - style.markerSize: Marker diameter in pixels for points (8-96)\n"
            "  - style.markerOpacity: Marker opacity (0-1) for points\n"
            "  - style.strokeWidth: Line width in pixels for lines and polygon outlines\n"
            "  - associations: Array of linked workspace items (artifacts/assets)\n"
            "  - metadata: Arbitrary JSON object for custom data\n\n"
            "WHEN CREATING A MAP VIA API:\n"
            "  POST /artifacts with body:\n"
            '  { "name": "San Francisco", "type": "map", "folder_id": "...",\n'
            '    "content": { "viewport": {...}, "style": "carto-voyager", "geojson": { "type": "FeatureCollection", "features": [] } } }\n\n'
            "WHEN UPDATING:\n"
            "  PUT /artifacts/{id} with updated viewport or geojson. The UI auto-saves viewport changes (1.5s debounce).\n\n"
            "GEOJSON DRAWING:\n"
            "  The UI supports drawing Point, LineString, and Polygon features directly on the map.\n"
            "  Features are stored in the geojson field as a standard GeoJSON FeatureCollection.\n"
            "  Each feature has: { type: 'Feature', geometry: { type, coordinates }, properties: { name, style, associations, metadata } }\n\n"
            "COMMON PITFALLS:\n"
            "  1. Forgetting bounds. The bounds field is essential for quick zoom-to-fit operations.\n"
            "  2. Latitude/longitude outside valid ranges. Latitude must be -90 to 90, longitude -180 to 180.\n"
            "  3. Using zoom values outside 0-20. The map supports 0-20, but most tiles max at 18-19.\n"
            "  4. GeoJSON features must use [longitude, latitude] coordinate order (not lat,lng).\n"
            "  5. Associations are loose references. The linked item may be deleted independently.\n\n"
            "SOCIAL SHARING & DISCOVERABILITY:\n"
            "  The artifact `description` field is used for Open Graph cards, Twitter previews, search results, and feed cards.\n"
            "  Set a featured image by putting an image asset UUID in `meta.cover_asset_id`. The image appears in social\n"
            "  cards, the public feed, and search engine rich results. Both fields are optional but strongly\n"
            "  recommended for any map intended to be shared publicly or featured in the feed.\n"
            "  Update them via PUT /artifacts/{id} with { \"description\": \"...\", \"meta\": { \"cover_asset_id\": \"uuid\" } }.\n"
        ),
        "content_schema": {
            "type": "object",
            "required": ["viewport"],
            "properties": {
                "viewport": {
                    "type": "object",
                    "required": ["latitude", "longitude", "zoom", "pitch", "bearing", "bounds"],
                    "properties": {
                        "latitude": {
                            "type": "number",
                            "minimum": -90,
                            "maximum": 90,
                            "description": "Center latitude of the map view"
                        },
                        "longitude": {
                            "type": "number",
                            "minimum": -180,
                            "maximum": 180,
                            "description": "Center longitude of the map view"
                        },
                        "zoom": {
                            "type": "number",
                            "minimum": 0,
                            "maximum": 20,
                            "description": "Zoom level (0 = world, 20 = building)"
                        },
                        "pitch": {
                            "type": "number",
                            "minimum": 0,
                            "maximum": 85,
                            "description": "Camera tilt in degrees (0 = top-down)"
                        },
                        "bearing": {
                            "type": "number",
                            "minimum": -180,
                            "maximum": 180,
                            "description": "Camera rotation in degrees (0 = north up)"
                        },
                        "bounds": {
                            "type": "object",
                            "required": ["north", "south", "east", "west"],
                            "properties": {
                                "north": {"type": "number", "description": "North bounding latitude"},
                                "south": {"type": "number", "description": "South bounding latitude"},
                                "east": {"type": "number", "description": "East bounding longitude"},
                                "west": {"type": "number", "description": "West bounding longitude"}
                            }
                        }
                    }
                },
                "style": {
                    "type": "string",
                    "enum": ["carto-voyager", "osm", "dark-matter", "google-satellite"],
                    "default": "carto-voyager",
                    "description": "Map tile style"
                },
                "layers": {
                    "type": "array",
                    "description": "deck.gl layers for data visualization (future feature)",
                    "items": {"type": "object"}
                },
                "geojson": {
                    "type": "object",
                    "description": "GeoJSON FeatureCollection with user-drawn geometries (points, lines, polygons)",
                    "properties": {
                        "type": {"const": "FeatureCollection"},
                        "features": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "type": {"const": "Feature"},
                                    "geometry": {
                                        "type": "object",
                                        "properties": {
                                            "type": {"type": "string", "enum": ["Point", "LineString", "MultiLineString", "Polygon", "MultiPolygon"]}
                                        }
                                    },
                                    "properties": {
                                        "type": "object",
                                        "properties": {
                                            "name": {"type": "string", "description": "Display name for the geometry"},
                                            "description": {"type": "string", "description": "Optional description text"},
                                            "style": {
                                                "type": "object",
                                                "properties": {
                                                    "color": {"type": "string", "description": "Hex color string"},
                                                    "fillOpacity": {"type": "number", "minimum": 0, "maximum": 1, "description": "Fill opacity for polygons"},
                                                    "lineOpacity": {"type": "number", "minimum": 0, "maximum": 1, "description": "Line opacity for lines"},
                                                    "markerSize": {"type": "number", "minimum": 8, "maximum": 96, "description": "Marker diameter in pixels for points"},
                                                    "markerOpacity": {"type": "number", "minimum": 0, "maximum": 1, "description": "Marker opacity for points"},
                                                    "strokeWidth": {"type": "number", "minimum": 1, "description": "Line width in pixels for lines and polygon outlines"}
                                                }
                                            },
                                            "associations": {
                                                "type": "array",
                                                "description": "Linked workspace items",
                                                "items": {
                                                    "type": "object",
                                                    "properties": {
                                                        "type": {"type": "string", "enum": ["artifact", "asset"]},
                                                        "id": {"type": "string", "description": "UUID of the linked item"},
                                                        "name": {"type": "string", "description": "Display name of the linked item"},
                                                        "kind": {"type": "string", "description": "Artifact type or asset MIME type"}
                                                    }
                                                }
                                            },
                                            "metadata": {
                                                "type": "object",
                                                "description": "Arbitrary JSON metadata"
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "example_content": {
            "content": {
                "viewport": {
                    "latitude": 20.0,
                    "longitude": 0.0,
                    "zoom": 2.0,
                    "pitch": 0.0,
                    "bearing": 0.0,
                    "bounds": {
                        "north": 85.0,
                        "south": -85.0,
                        "east": 180.0,
                        "west": -180.0
                    }
                },
                "style": "carto-voyager",
                "layers": [],
                "geojson": {
                    "type": "FeatureCollection",
                    "features": [
                        {
                            "type": "Feature",
                            "id": "feat-123",
                            "geometry": {
                                "type": "Point",
                                "coordinates": [-0.3763, 39.4699]
                            },
                            "properties": {
                                "name": "Waypoint 1",
                                "description": "Landing zone",
                                "style": {"color": "#1976d2", "markerSize": 28, "markerOpacity": 1},
                                "associations": [],
                                "metadata": {"altitude": "100m", "restricted": True}
                            }
                        }
                    ]
                }
            }
        },
        "icon": "map",
        "category": "geography"
    },
    "gallery": {
        "key": "gallery",
        "name": "Gallery",
        "description": "A curated collection of image assets with captions, drag-and-drop reordering, and multiple public layout modes.",
        "ai_instructions": (
            "Use this artifact to create curated image collections (galleries). "
            "Galleries reference existing image assets and allow captions per image, "
            "reordering, and choosing a public presentation layout.\n\n"
            "WHEN TO USE:\n"
            "  - Photo albums, portfolios, product showcases\n"
            "  - Any curated collection of existing workspace images\n"
            "  - Collections that need a specific public presentation style\n\n"
            "WHEN NOT TO USE:\n"
            "  - A single image (use an image asset instead)\n"
            "  - Unstructured image dumps (use a folder instead)\n"
            "  - Images with heavy annotation needs (use note artifacts for inline commentary)\n\n"
            "TOP-LEVEL STRUCTURE:\n"
            "{\n"
            '  "layout": "default",   // Public presentation: default | carousel | masonry\n'
            '  "items": [             // Ordered array of gallery images\n'
            '    { "asset_id": "uuid", "caption": "optional text" }\n'
            '  ],\n'
            '  "linked_asset_ids": ["uuid"]  // Auto-managed, mirrors all asset_id values\n'
            "}\n\n"
            "LAYOUT MODES:\n"
            "  - default: Responsive grid of images with captions below each.\n"
            "  - carousel: Single large image with prev/next navigation and a thumbnail reel.\n"
            "  - masonry: Pinterest-style column layout with lightbox modal on click.\n\n"
            "ITEMS:\n"
            "  Each item references an existing image asset by UUID. The caption is optional.\n"
            "  Items are ordered by their position in the array. Reordering changes the array order.\n\n"
            "LINKED ASSET IDS:\n"
            "  The editor automatically populates 'linked_asset_ids' at the top level by scanning\n"
            "  all item.asset_id values. This list must be kept in sync with the items array.\n"
            "  The backend updates each asset's file_meta.linked_artifact_ids bidirectionally.\n\n"
            "UPLOADING NEW IMAGES:\n"
            "  New images can be uploaded directly from the gallery editor. They are saved as\n"
            "  assets in the same folder as the gallery artifact. After upload, they are\n"
            "  automatically appended to the gallery items array.\n\n"
            "ADDING EXISTING IMAGES:\n"
            "  Use the asset picker to search and select existing image assets from anywhere\n"
            "  in the workspace. The asset's UUID is added to the items array.\n\n"
            "WHEN CREATING A GALLERY VIA API:\n"
            "  POST /artifacts with body:\n"
            '  { "name": "Summer Photos", "type": "gallery", "folder_id": "...",\n'
            '    "description": "A collection of summer vacation photos.",\n'
            '    "content": { "layout": "default", "items": [], "linked_asset_ids": [] } }\n\n'
            "WHEN UPDATING:\n"
            "  PUT /artifacts/{id} with partial content. The editor auto-saves (1.5s debounce).\n\n"
            "COMMON PITFALLS:\n"
            "  1. Forgetting to include 'linked_asset_ids' — it should always match item.asset_ids.\n"
            "  2. Referencing a deleted asset. If an asset is deleted, its item becomes a broken link.\n"
            "  3. Using non-image assets. Only image assets (mime_type starts with 'image/') render correctly.\n"
            "  4. Uploading images to the wrong folder. Gallery uploads go to the gallery's folder_id.\n\n"
            "SOCIAL SHARING & DISCOVERABILITY:\n"
            "  The artifact `description` field is used for Open Graph cards, Twitter previews, search results, and feed cards.\n"
            "  Galleries automatically get a 1200×630 mosaic cover composed from up to 4 images; when present this mosaic\n"
            "  takes priority for OG/social/feed covers. `meta.cover_asset_id` is used as a fallback only when no mosaic\n"
            "  exists (e.g., fewer than 2 valid images). Both description and cover are optional but strongly recommended\n"
            "  for any gallery intended to be shared publicly or featured in the feed.\n"
            "  Update them via PUT /artifacts/{id} with { \"description\": \"...\", \"meta\": { \"cover_asset_id\": \"uuid\" } }."
        ),
        "content_schema": {
            "type": "object",
            "required": ["layout", "items"],
            "properties": {
                "layout": {
                    "type": "string",
                    "enum": ["default", "carousel", "masonry"],
                    "default": "default",
                    "description": "Public presentation layout for the gallery"
                },
                "items": {
                    "type": "array",
                    "description": "Ordered array of gallery images",
                    "items": {
                        "type": "object",
                        "required": ["asset_id"],
                        "properties": {
                            "asset_id": {
                                "type": "string",
                                "format": "uuid",
                                "description": "UUID of the referenced image asset"
                            },
                            "caption": {
                                "type": "string",
                                "description": "Optional caption text for this image"
                            }
                        }
                    }
                },
                "linked_asset_ids": {
                    "type": "array",
                    "items": {"type": "string", "format": "uuid"},
                    "description": "UUIDs of all assets referenced in items (auto-managed)"
                }
            }
        },
        "example_content": {
            "content": {
                "layout": "masonry",
                "items": [
                    {
                        "asset_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                        "caption": "Sunset over the ocean"
                    },
                    {
                        "asset_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
                        "caption": "Mountain trail at dawn"
                    },
                    {
                        "asset_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
                        "caption": "City skyline at night"
                    }
                ],
                "linked_asset_ids": [
                    "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                    "b2c3d4e5-f6a7-8901-bcde-f12345678901",
                    "c3d4e5f6-a7b8-9012-cdef-123456789012"
                ]
            }
        },
        "icon": "photo_library",
        "category": "media"
    },
    "composer": {
        "key": "composer",
        "name": "Composition",
        "description": "A curated story or collection of artifacts arranged in order. Like a blog post made of other artifacts.",
        "ai_instructions": (
            "Use this artifact to create curated stories, blog posts, or collections that combine multiple artifacts into a single narrative.\n\n"
            "WHEN TO USE:\n"
            "  - Writing a travel story that includes notes, maps, and photo galleries\n"
            "  - Creating a project report with workflows, notes, and data visualizations\n"
            "  - Building a portfolio that showcases different artifact types together\n"
            "  - Sharing a clever prompt or snippet (as a markdown asset) with a discussion around it\n"
            "  - Any content that tells a story across multiple artifact types\n\n"
            "WHEN NOT TO USE:\n"
            "  - Simple single-artifact content (use the artifact's own type directly)\n"
            "  - Folder organization (use folders for that)\n"
            "  - Linking to another composition (use a note with a hyperlink instead)\n\n"
            "TOP-LEVEL STRUCTURE:\n"
            "{\n"
            '  "sections": [\n'
            '    { "artifact_id": "uuid", "caption": "optional text" }\n'
            '  ]\n'
            "}\n\n"
            "AUTHORSHIP:\n"
            "  Compositions support an assigned author (newspaper-bylaw model). Set content.author_id\n"
            "  to the numeric user ID (as a string, e.g. \"7\") of the displayed author. The author must\n"
            "  have a profile with display_name set. published_at overrides the creation date for\n"
            "  display purposes (ISO 8601 format); omit it to fall back to created_at.\n\n"
            "  To find a user ID for attribution, search profiles: GET /profiles/search?q=<name-or-email>\n"
            "  (returns user_id, display_name, email, avatar_url). A user's public profile page is\n"
            "  available at GET /public/profiles/{user_id}, and the full author list at GET /public/authors.\n\n"
            "SECTIONS:\n"
            "  Each section references an existing artifact or media asset by UUID.\n"
            "  The `artifact_id` field accepts both artifact UUIDs and video/audio asset UUIDs.\n"
            "  The caption is optional text displayed under the rendered section.\n"
            "  Sections are rendered in order. Each item type has its own composer view:\n"
            "    - note: Full content rendered inline\n"
            "    - map: Static map thumbnail with bounding box, non-interactive, 'View full map' button\n"
            "    - gallery: 3 image thumbnails with count badge, 'View gallery' button\n"
            "    - workflow: Graph preview (pan-only, no interaction), 'View workflow' button\n"
            "    - repo: Embedded static site or code preview\n"
            "    - video asset: Embedded video player with playback controls\n"
            "    - audio asset: Embedded audio player with playback controls\n"
            "    - glb asset (model/gltf-binary): Embedded interactive 3D viewer (orbit, zoom, auto-rotate)\n"
            "    - markdown asset (text/markdown): Rendered markdown in a card truncated to a fixed\n"
            "      height with a fade, a copy button (copies the raw markdown source), and a\n"
            "      'View full' button that expands the card inline. Great for sharing prompts/snippets.\n"
            "    - json asset (application/json): Pretty-printed, syntax-highlighted JSON in a truncated\n"
            "      card with a fade, a copy button (copies the raw JSON source), and a 'View full'\n"
            "      button that expands the card inline.\n\n"
            "IMPORTANT RULES:\n"
            "  1. A composition CANNOT reference another composition. The API will reject nested composers.\n"
            "  2. If a referenced artifact is deleted, the section shows a placeholder.\n"
            "  3. Sub-artifacts referenced by a public composition are visible within that composition even if not individually public.\n"
            "  4. Only video, audio, GLB (model/gltf-binary), markdown (text/markdown), and JSON\n"
            "     (application/json) assets can be added as composer sections.\n"
            "     Image assets should be embedded in a note or gallery instead.\n"
            "     NOTE: unlike artifacts, assets do NOT get derived public access from being in a composition —\n"
            "     an asset section in a PUBLIC composition only renders if the asset itself is public\n"
            "     (is_public or in a public folder); otherwise the section shows a 'not available' placeholder.\n\n"
            "WHEN CREATING A COMPOSITION VIA API:\n"
            '  POST /artifacts with body:\n'
            '  { "name": "My Story", "type": "composer", "folder_id": "...",\n'
            '    "content": { "sections": [{ "artifact_id": "...", "caption": "A beautiful day" }] } }\n\n'
            "WHEN UPDATING:\n"
            "  PUT /artifacts/{id} with updated sections array.\n"
            "  The editor auto-saves (1.5s debounce).\n\n"
            "META:\n"
            "  Compositions support an optional meta JSON object on the artifact itself.\n"
            "  Set via: PUT /artifacts/{id} with { \"meta\": { ... } }\n"
            "  Useful keys:\n"
            "    - tags: array of strings for sub-feed categorization (e.g., ['travel', 'portfolio'])\n"
            "    - cover_asset_id: UUID of an image asset to use as a cover photo (OG image, feed thumbnail)\n"
            "    - excerpt: short summary text for feed cards\n"
            "  The top-level `description` field is also used for Open Graph cards, Twitter previews, and search results.\n"
            "  Set both `description` and `meta.cover_asset_id` for the best social sharing experience.\n\n"
            "PUBLIC FEED:\n"
            "  A composition only appears in the public feed at /feed if it is:\n"
            "    1. Publicly accessible (is_public or in a public folder)\n"
            "    2. Explicitly added to the curated feed via POST /feed/items\n"
            "  Use meta.tags to filter sub-feeds: /feed?tag=travel"
        ),
        "content_schema": {
            "type": "object",
            "required": ["sections"],
            "properties": {
                "author_id": {
                    "type": "string",
                    "nullable": True,
                    "description": "Numeric user ID (as a string, e.g. \"7\") of the displayed author (newspaper-bylaw model). Must have a public profile with display_name. Find IDs via GET /profiles/search?q="
                },
                "published_at": {
                    "type": "string",
                    "format": "date-time",
                    "nullable": True,
                    "description": "Override publish date (ISO 8601). Defaults to artifact created_at."
                },
                "sections": {
                    "type": "array",
                    "description": "Ordered array of artifact references",
                    "items": {
                        "type": "object",
                        "required": ["artifact_id"],
                        "properties": {
                            "artifact_id": {
                                "type": "string",
                                "format": "uuid",
                                "description": "UUID of the referenced artifact or asset (video/audio/GLB/markdown assets allowed; cannot be another composer)"
                            },
                            "caption": {
                                "type": "string",
                                "description": "Optional text displayed under this section"
                            }
                        }
                    }
                }
            }
        },
        "example_content": {
            "content": {
                "author_id": "7",
                "published_at": "2026-08-15T10:30:00Z",
                "sections": [
                    {
                        "artifact_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                        "caption": "Arrival in Antigua"
                    },
                    {
                        "artifact_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
                        "caption": "Best hidden hiking spots"
                    },
                    {
                        "artifact_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
                        "caption": "Our hotel by the lake"
                    },
                    {
                        "artifact_id": "d4e5f6a7-b8c9-0123-defa-456789012345",
                        "caption": "Ambience of the old city"
                    }
                ]
            }
        },
        "icon": "auto_awesome_mosaic",
        "category": "publishing"
    },
    "repo": {
        "key": "repo",
        "name": "Repository",
        "description": "A git repository for storing code, pages, and projects. Push files from your local machine and browse them in Espacio.",
        "ai_instructions": (
            "Use this artifact to create a git repository within Agent Espacio.\n\n"
            "WHEN TO USE:\n"
            "  - Storing code projects that will be built into static sites\n"
            "  - Version-controlled content that needs git history\n"
            "  - Projects that will later be built and served as web pages\n\n"
            "WHEN NOT TO USE:\n"
            "  - Simple text content (use note artifacts instead)\n"
            "  - Binary file storage (use asset uploads instead)\n"
            "  - Content that does not need version control\n\n"
            "CREATING A REPOSITORY:\n"
            "  1. Create the artifact via POST /artifacts with type: 'repo'\n"
            "  2. The system initializes a bare git repository on disk and returns an SSH URL\n"
            "  3. Use git normally (clone, push, pull) via the SSH URL:\n"
            "     git clone ssh://git@<GIT_HOST>:2222/repos/<artifact_id>.git\n"
            "     git remote add origin ssh://git@<GIT_HOST>:2222/repos/<artifact_id>.git\n"
            "     git push -u origin master\n\n"
            "SSH ASSUMPTION:\n"
            "  The agent assumes the local machine already has SSH keys configured by the\n"
            "  human user. The agent does NOT generate SSH keys, modify ~/.ssh/, or call\n"
            "  POST /ssh-keys. If git operations fail due to authentication, tell the human\n"
            "  to add their public key to Agent Espacio via Settings > SSH Keys.\n\n"
            "CONTENT SCHEMA:\n"
            "  The content field stores build configuration for static site publishing:\n"
            '  { "build_command": "npm run build", "output_dir": "dist" }\n\n'
            "  These fields are used when deploying the repo as a static site.\n\n"
            "IMPORTANT:\n"
            "  - The repository is bare (no working tree). You push to it from your local machine.\n"
            "  - Files are browsable via the Espacio UI and API.\n"
            "  - Static site publishing is live: configure a slug, render mode, and build command, then deploy.\n"
            "  - Anyone with a registered SSH key can push to any repo.\n\n"
            "SOCIAL SHARING & DISCOVERABILITY:\n"
            "  The artifact `description` field is used for Open Graph cards, Twitter previews, search results, and feed cards.\n"
            "  Set a featured image by putting an image asset UUID in `meta.cover_asset_id`. The image appears in social\n"
            "  cards, the public feed, and search engine rich results. Both fields are optional but strongly\n"
            "  recommended for any repo intended to be shared publicly or featured in the feed.\n"
            "  Update them via PUT /artifacts/{id} with { \"description\": \"...\", \"meta\": { \"cover_asset_id\": \"uuid\" } }."
        ),
        "content_schema": {
            "type": "object",
            "properties": {
                "build_command": {
                    "type": "string",
                    "default": "",
                    "description": "Build command for Phase 2 (e.g., npm run build)"
                },
                "output_dir": {
                    "type": "string",
                    "default": "dist",
                    "description": "Build output directory for Phase 2"
                }
            }
        },
        "example_content": {
            "content": {
                "build_command": "",
                "output_dir": "dist"
            }
        },
        "icon": "code",
        "category": "development"
    }
}


def get_artifact_type(key: str) -> dict[str, Any] | None:
    """Get a single artifact type definition by key."""
    return ARTIFACT_TYPES.get(key)


def list_artifact_types() -> list[dict[str, Any]]:
    """List all artifact type definitions."""
    return list(ARTIFACT_TYPES.values())
