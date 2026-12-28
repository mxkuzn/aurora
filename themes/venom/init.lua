vim.opt.termguicolors=true
vim.opt.number=true
vim.opt.cursorline=true
vim.opt.signcolumn="yes"
vim.opt.ignorecase=true
vim.opt.smartcase=true
vim.opt.expandtab=true
vim.opt.shiftwidth=4
vim.opt.tabstop=4
vim.cmd("syntax enable")
vim.cmd("filetype plugin indent on")
vim.g.colors_name="aurora_venom"
vim.api.nvim_set_hl(0,"Normal",{fg="#edf4d8",bg="#0c100a"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#edf4d8",bg="#22291b"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#22291b"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#c0c7ae",bg="#0c100a"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#d295ff",bg="#22291b"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#d295ff",bg="#22291b"})
vim.api.nvim_set_hl(0,"Visual",{fg="#edf4d8",bg="#445723"})
vim.api.nvim_set_hl(0,"Comment",{fg="#c0c7ae",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#d295ff",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#bcfa3f",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#bcfa3f",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#c7ca9b",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#d295ff",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#c7ca9b",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff6b8b",bg="#22291b"})
vim.api.nvim_set_hl(0,"Search",{fg="#0c100a",bg="#bcfa3f"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#edf4d8",bg="#22291b"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#edf4d8",bg="#445723"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
