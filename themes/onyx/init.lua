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
vim.g.colors_name="aurora_onyx"
vim.api.nvim_set_hl(0,"Normal",{fg="#ededf8",bg="#09080d"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#ededf8",bg="#21151e"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#21151e"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#c0bdc8",bg="#09080d"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#a9b6ce",bg="#21151e"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#a9b6ce",bg="#21151e"})
vim.api.nvim_set_hl(0,"Visual",{fg="#ededf8",bg="#52202f"})
vim.api.nvim_set_hl(0,"Comment",{fg="#c0bdc8",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#a9b6ce",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#ff456a",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#ff456a",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#d67b9a",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#a9b6ce",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#d67b9a",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff5675",bg="#21151e"})
vim.api.nvim_set_hl(0,"Search",{fg="#09080d",bg="#ff456a"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#ededf8",bg="#21151e"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#ededf8",bg="#52202f"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
