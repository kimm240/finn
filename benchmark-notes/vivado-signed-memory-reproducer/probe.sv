`timescale 1ns/1ps
module signext_probe(input logic clk, rst, we, run,
 input logic [7:0] addr, input logic signed [7:0] in_data,
 input logic stage, input logic signed [15:0] alt, input logic signed [7:0] weight,
 output logic signed [31:0] result);
`ifdef FIXED_INPUT
 logic signed [7:0] inp [0:255];
`else
 logic signed [15:0] inp [0:255];
`endif
 function automatic logic signed [15:0] source_value(input integer st, input integer i);
  if (i < 0 || i >= 256) source_value=0;
  else case (st)
`ifdef FIXED_INPUT
    0: source_value={{8{inp[i][7]}},inp[i][7:0]};
`else
    0: source_value=inp[i];
`endif
    1: source_value=alt;
    default: source_value=0;
   endcase
 endfunction
 always_ff @(posedge clk) begin
  if (rst) result<=0;
  else begin
`ifdef FIXED_INPUT
   if (we) inp[addr]<=in_data;
`else
   if (we) inp[addr]<={{8{in_data[7]}},in_data};
`endif
   if (run) result<=$signed(source_value(stage,addr))*$signed(weight);
  end
 end
endmodule
