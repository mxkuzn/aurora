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
vim.g.colors_name="aurora_taiga"
vim.api.nvim_set_hl(0,"Normal",{fg="#d7e9ed",bg="#080f15"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#d7e9ed",bg="#182c36"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#182c36"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#b6ccd3",bg="#080f15"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#9fc9ee",bg="#182c36"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#9fc9ee",bg="#182c36"})
vim.api.nvim_set_hl(0,"Visual",{fg="#d7e9ed",bg="#264b51"})
vim.api.nvim_set_hl(0,"Comment",{fg="#b6ccd3",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#9fc9ee",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#9adbd2",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#9adbd2",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#ffbb82",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#9fc9ee",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#ffbb82",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff8176",bg="#182c36"})
vim.api.nvim_set_hl(0,"Search",{fg="#080f15",bg="#9adbd2"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#d7e9ed",bg="#182c36"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#d7e9ed",bg="#264b51"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
