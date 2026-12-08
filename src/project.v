`default_nettype none
// Inputs must meet setup/hold. One synchronous clock domain, no derived clocks.
module tt_um_cguofan_alu8 (
    input wire [7:0] ui_in,
    output reg [7:0] uo_out,
    input wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input wire ena,
    input wire clk,
    input wire rst_n
);
    reg [7:0] a, b, result;
    reg carry, zero, negative, overflow;
    wire [1:0] command = uio_in[1:0];
    wire [2:0] opcode = uio_in[4:2];
    wire [7:0] lhs = uio_in[5] ? result : a;
    wire subtract = (opcode == 3'd1);
    // One adder for ADD/SUB. For subtraction, carry means NO borrow.
    wire [8:0] sum = {1'b0, lhs} + {1'b0, (b ^ {8{subtract}})}
                     + {8'b0, subtract};
    reg [7:0] next_result;
    reg next_carry, next_overflow;
    always @* begin
        next_result = 8'b0;
        next_carry = 1'b0;
        next_overflow = 1'b0;
        case (opcode)
            3'd0, 3'd1: begin
                next_result = sum[7:0];
                next_carry = sum[8];
                next_overflow = (lhs[7] ^ sum[7]) &
                                ~(lhs[7] ^ b[7] ^ subtract);
            end
            3'd2: next_result = lhs & b;
            3'd3: next_result = lhs | b;
            3'd4: next_result = lhs ^ b;
            3'd5: next_result = ~lhs;
            3'd6: begin
                next_result = {lhs[6:0], 1'b0};
                next_carry = lhs[7];
            end
            3'd7: begin
                next_result = {1'b0, lhs[7:1]};
                next_carry = lhs[0];
            end
        endcase
    end
    always @(posedge clk) begin
        if (!rst_n) begin
            a <= 0;
            b <= 0;
            result <= 0;
            carry <= 0;
            zero <= 1;
            negative <= 0;
            overflow <= 0;
        end else if (ena) begin
            case (command)
                2'd1: a <= ui_in;
                2'd2: b <= ui_in;
                2'd3: begin
                    result <= next_result;
                    carry <= next_carry;
                    zero <= (next_result == 0);
                    negative <= next_result[7];
                    overflow <= next_overflow;
                end
                default: begin end
            endcase
        end
    end
    always @* begin
        case (uio_in[7:6])
            2'd0: uo_out = result;
            2'd1: uo_out = a;
            2'd2: uo_out = b;
            2'd3: uo_out = {4'b0, overflow, negative, zero, carry};
        endcase
    end
    assign uio_out = 8'b0;
    assign uio_oe = 8'b0;
endmodule
`default_nettype wire
