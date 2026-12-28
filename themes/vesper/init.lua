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
vim.g.colors_name="aurora_vesper"
vim.api.nvim_set_hl(0,"Normal",{fg="#f9e6ce",bg="#100a0b"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#f9e6ce",bg="#291316"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#291316"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#dcbfa9",bg="#100a0b"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#ffd18b",bg="#291316"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#ffd18b",bg="#291316"})
vim.api.nvim_set_hl(0,"Visual",{fg="#f9e6ce",bg="#65202a"})
vim.api.nvim_set_hl(0,"Comment",{fg="#dcbfa9",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#ffd18b",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#eeae71",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#eeae71",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#e98778",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#ffd18b",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#e98778",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff505f",bg="#291316"})
vim.api.nvim_set_hl(0,"Search",{fg="#29120b",bg="#eeae71"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#f9e6ce",bg="#291316"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#f9e6ce",bg="#65202a"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
