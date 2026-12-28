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
vim.g.colors_name="aurora_malachite"
vim.api.nvim_set_hl(0,"Normal",{fg="#e1f6ed",bg="#061410"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#e1f6ed",bg="#102e25"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#102e25"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#b3cac1",bg="#061410"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#e5bc6f",bg="#102e25"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#e5bc6f",bg="#102e25"})
vim.api.nvim_set_hl(0,"Visual",{fg="#e1f6ed",bg="#225542"})
vim.api.nvim_set_hl(0,"Comment",{fg="#b3cac1",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#e5bc6f",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#60deab",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#60deab",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#a0ce8e",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#e5bc6f",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#a0ce8e",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#fb7970",bg="#102e25"})
vim.api.nvim_set_hl(0,"Search",{fg="#061410",bg="#60deab"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#e1f6ed",bg="#102e25"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#e1f6ed",bg="#225542"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
