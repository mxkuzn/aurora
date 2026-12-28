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
vim.g.colors_name="aurora_cobalt"
vim.api.nvim_set_hl(0,"Normal",{fg="#f1f4ff",bg="#070e27"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#f1f4ff",bg="#12255a"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#12255a"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#c0c6db",bg="#070e27"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#ff794f",bg="#12255a"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#ff794f",bg="#12255a"})
vim.api.nvim_set_hl(0,"Visual",{fg="#f1f4ff",bg="#273f7e"})
vim.api.nvim_set_hl(0,"Comment",{fg="#c0c6db",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#ff794f",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#729dff",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#729dff",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#b68cab",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#ff794f",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#b68cab",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff805d",bg="#12255a"})
vim.api.nvim_set_hl(0,"Search",{fg="#070e27",bg="#729dff"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#f1f4ff",bg="#12255a"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#f1f4ff",bg="#273f7e"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
