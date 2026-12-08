`timescale 1ns/1ps
module tb;
    reg clk = 0;
    reg rst_n = 1;
    reg ena = 1;
    reg [7:0] ui_in = 0;
    reg [7:0] uio_in = 0;
    wire [7:0] uo_out, uio_out, uio_oe;
`ifdef GL_TEST
    // The manufactured netlist has inout supply ports, requiring nets.
    supply1 VPWR;
    supply0 VGND;
`endif
    tt_um_cguofan_alu8 dut (
`ifdef GL_TEST
        .VPWR(VPWR), .VGND(VGND),
`endif
        .clk(clk), .rst_n(rst_n), .ena(ena), .ui_in(ui_in),
        .uio_in(uio_in), .uo_out(uo_out), .uio_out(uio_out), .uio_oe(uio_oe)
    );
    // No default waveform: the exhaustive sweep would create a huge file.
endmodule
