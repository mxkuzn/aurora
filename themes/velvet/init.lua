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
vim.g.colors_name="aurora_velvet"
vim.api.nvim_set_hl(0,"Normal",{fg="#fce4ee",bg="#190e1b"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#fce4ee",bg="#3d1c33"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#3d1c33"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#d2b8c5",bg="#190e1b"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#ebab80",bg="#3d1c33"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#ebab80",bg="#3d1c33"})
vim.api.nvim_set_hl(0,"Visual",{fg="#fce4ee",bg="#683550"})
vim.api.nvim_set_hl(0,"Comment",{fg="#d2b8c5",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#ebab80",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#ff8db6",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#ff8db6",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#f59b9c",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#ebab80",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#f59b9c",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff708b",bg="#3d1c33"})
vim.api.nvim_set_hl(0,"Search",{fg="#190e1b",bg="#ff8db6"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#fce4ee",bg="#3d1c33"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#fce4ee",bg="#683550"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
