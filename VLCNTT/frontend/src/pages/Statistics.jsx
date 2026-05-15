import React, { useState } from 'react';
import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Listbox, Transition } from '@headlessui/react';
import { ChevronDownIcon, CheckIcon } from '@heroicons/react/24/outline';
import { useFoodHistory, useWaterHistory } from '../api/hooks';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

const Statistics = () => {
  // State cho filter
  const [year, setYear] = useState(new Date().getFullYear());
  const [month, setMonth] = useState(new Date().getMonth() + 1); // JS month: 0-11
  const device_id = localStorage.getItem('device_id') || 'pet-feeder';

  // Query data từ API
  const foodQuery = useFoodHistory({ device_id, year, month });
  const waterQuery = useWaterHistory({ device_id, year, month });

  // Tạo mảng năm và tháng cho dropdown
  const yearOptions = Array.from({ length: 5 }, (_, i) => ({ 
    value: new Date().getFullYear() - i, 
    label: `${new Date().getFullYear() - i}` 
  }));
  const monthNames = ['January', 'February', 'March', 'April', 'May', 'June', 
                     'July', 'August', 'September', 'October', 'November', 'December'];
  const monthOptions = Array.from({ length: 12 }, (_, i) => ({ 
    value: i + 1, 
    label: monthNames[i] 
  }));

  // ChartJS data format
  const foodChartData = {
    labels: foodQuery.data?.labels || [],
    datasets: [
      {
        label: 'Food feed count',
        data: foodQuery.data?.data || [],
        backgroundColor: '#22C55E',
        borderRadius: 6,
      },
    ],
  };
  const waterChartData = {
    labels: waterQuery.data?.labels || [],
    datasets: [
      {
        label: 'Water provide count',
        data: waterQuery.data?.data || [],
        backgroundColor: '#38BDF8',
        borderRadius: 6,
      },
    ],
  };

  // ChartJS options cho trục y động theo giá trị max
  const foodMax = foodQuery.data?.max || 5;
  const waterMax = waterQuery.data?.max || 5;
  const barOptionsFood = {
    plugins: { legend: { display: false } },
    scales: {
      y: {
        beginAtZero: true,
        min: 0,
        max: foodMax < 5 ? 5 : foodMax,
        ticks: {
          stepSize: 1,
          callback: function(value) { return Number.isInteger(value) ? value : null; },
        },
      },
    },
  };
  const barOptionsWater = {
    plugins: { legend: { display: false } },
    scales: {
      y: {
        beginAtZero: true,
        min: 0,
        max: waterMax < 5 ? 5 : waterMax,
        ticks: {
          stepSize: 1,
          callback: function(value) { return Number.isInteger(value) ? value : null; },
        },
      },
    },
  };

  return (
    <div className="min-h-screen bg-[#F3F4F6] pb-4">
      <div className="max-w-md mx-auto pt-4 px-2">
        <h1 className="text-2xl font-bold text-black mb-1">Statistic</h1>
        <p className="text-gray-500 mb-4">Analyze pet's consumption</p>
        {/* Filter controls */}
        <div className="flex gap-3 mb-4">
          {/* Month Selector */}
          <div className="relative flex-1">
            <Listbox value={month} onChange={setMonth}>
              <div className="relative">
                <Listbox.Button className="relative w-full cursor-pointer rounded-lg bg-white py-3 pl-4 pr-10 text-left shadow-md border-2 border-[#22C55E] focus:outline-none focus:ring-2 focus:ring-[#22C55E] focus:ring-opacity-50 hover:bg-[#f0fdf4] transition-all duration-150">
                  <span className="block truncate font-semibold text-gray-700">
                    {monthOptions.find(m => m.value === month)?.label}
                  </span>
                  <span className="pointer-events-none absolute inset-y-0 right-0 flex items-center pr-2">
                    <ChevronDownIcon
                      className="h-5 w-5 text-[#22C55E]"
                      aria-hidden="true"
                    />
                  </span>
                </Listbox.Button>
                <Transition
                  leave="transition ease-in duration-100"
                  leaveFrom="opacity-100"
                  leaveTo="opacity-0"
                >
                  <Listbox.Options className="absolute z-10 mt-1 max-h-60 w-full overflow-auto rounded-lg bg-white py-1 text-base shadow-lg ring-1 ring-black ring-opacity-5 focus:outline-none">
                    {monthOptions.map((month) => (
                      <Listbox.Option
                        key={month.value}
                        className={({ active }) =>
                          `relative cursor-pointer select-none py-2 pl-10 pr-4 ${
                            active ? 'bg-[#22C55E] text-white' : 'text-gray-900'
                          }`
                        }
                        value={month.value}
                      >
                        {({ selected }) => (
                          <>
                            <span
                              className={`block truncate font-semibold ${
                                selected ? 'font-bold' : 'font-normal'
                              }`}
                            >
                              {month.label}
                            </span>
                            {selected ? (
                              <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-[#22C55E]">
                                <CheckIcon className="h-5 w-5" aria-hidden="true" />
                              </span>
                            ) : null}
                          </>
                        )}
                      </Listbox.Option>
                    ))}
                  </Listbox.Options>
                </Transition>
              </div>
            </Listbox>
          </div>

          {/* Year Selector */}
          <div className="relative flex-1">
            <Listbox value={year} onChange={setYear}>
              <div className="relative">
                <Listbox.Button className="relative w-full cursor-pointer rounded-lg bg-white py-3 pl-4 pr-10 text-left shadow-md border-2 border-[#22C55E] focus:outline-none focus:ring-2 focus:ring-[#22C55E] focus:ring-opacity-50 hover:bg-[#f0fdf4] transition-all duration-150">
                  <span className="block truncate font-semibold text-gray-700">
                    {yearOptions.find(y => y.value === year)?.label}
                  </span>
                  <span className="pointer-events-none absolute inset-y-0 right-0 flex items-center pr-2">
                    <ChevronDownIcon
                      className="h-5 w-5 text-[#22C55E]"
                      aria-hidden="true"
                    />
                  </span>
                </Listbox.Button>
                <Transition
                  leave="transition ease-in duration-100"
                  leaveFrom="opacity-100"
                  leaveTo="opacity-0"
                >
                  <Listbox.Options className="absolute z-10 mt-1 max-h-60 w-full overflow-auto rounded-lg bg-white py-1 text-base shadow-lg ring-1 ring-black ring-opacity-5 focus:outline-none">
                    {yearOptions.map((year) => (
                      <Listbox.Option
                        key={year.value}
                        className={({ active }) =>
                          `relative cursor-pointer select-none py-2 pl-10 pr-4 ${
                            active ? 'bg-[#22C55E] text-white' : 'text-gray-900'
                          }`
                        }
                        value={year.value}
                      >
                        {({ selected }) => (
                          <>
                            <span
                              className={`block truncate font-semibold ${
                                selected ? 'font-bold' : 'font-normal'
                              }`}
                            >
                              {year.label}
                            </span>
                            {selected ? (
                              <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-[#22C55E]">
                                <CheckIcon className="h-5 w-5" aria-hidden="true" />
                              </span>
                            ) : null}
                          </>
                        )}
                      </Listbox.Option>
                    ))}
                  </Listbox.Options>
                </Transition>
              </div>
            </Listbox>
          </div>
        </div>
        {/* Food chart */}
        <div className="bg-white rounded-xl shadow p-4 mb-4">
          <h3 className="font-bold text-lg mb-2">Food feed count per day</h3>
          <div className="w-full h-56">
            {foodQuery.isLoading ? <div>Loading...</div> : <Bar data={foodChartData} options={barOptionsFood} />}
          </div>
        </div>
        {/* Water chart */}
        <div className="bg-white rounded-xl shadow p-4 mb-4">
          <h3 className="font-bold text-lg mb-2">Water feed count per day</h3>
          <div className="w-full h-56">
            {waterQuery.isLoading ? <div>Loading...</div> : <Bar data={waterChartData} options={barOptionsWater} />}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Statistics;
